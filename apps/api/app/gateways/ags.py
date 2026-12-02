"""AGS 沙盒网关（E2B 兼容协议；每游戏一个；COS 存储挂载）。

- 数据面 = E2B 官方 SDK；`metadata["x-mounts"]` 为 AGS 私有扩展。
- 沙盒内访问挂载点必须以 `user="root"` 执行；挂载路径 `/workspace/{work,input}`。
- 实例 ID 落 `games.sandbox_id`，创建 / 复用；沙盒有生命周期（timeout）。
"""

import json
import time
from typing import Any

from e2b import Sandbox
from e2b.sandbox.commands.command_handle import CommandExitException

from app.core.constants import (
    GAME_SERVER_HEALTH_COMMAND,
    GAME_SERVER_PORT,
    SANDBOX_INPUT_ROOT,
    SANDBOX_MODE_BROWSER,
    SANDBOX_MODE_LITE,
    SANDBOX_NOVNC_PORT,
    SANDBOX_WORK_ROOT,
)
from app.core.exceptions import UpstreamError


class AgsGateway:
    def __init__(
        self,
        *,
        domain: str,
        api_key: str,
        templates: dict[str, str],
        timeout_seconds: int,
    ) -> None:
        self._domain = domain
        self._api_key = api_key
        self._templates = templates
        self._timeout_seconds = timeout_seconds

    def _template_for(self, mode: str) -> str:
        template = self._templates.get(mode)
        if template is None:
            raise UpstreamError(f"未知沙盒模式：{mode}")
        return template

    def _kwargs(self) -> dict[str, Any]:
        return {"api_key": self._api_key, "domain": self._domain}

    def connect(self, sandbox_id: str) -> Sandbox | None:
        try:
            return Sandbox.connect(sandbox_id, **self._kwargs())
        except Exception:
            return None

    def _require(self, sandbox_id: str) -> Sandbox:
        sandbox = self.connect(sandbox_id)
        if sandbox is None:
            raise UpstreamError("沙盒不存在或已过期，请重新进入游戏会话")
        return sandbox

    def ensure(
        self,
        *,
        game_id: str,
        sandbox_id: str | None,
        envs: dict[str, Any] | None,
        mode: str,
    ) -> tuple[str, bool]:
        """创建 / 复用沙盒。返回 (sandbox_id, created)。"""
        if sandbox_id:
            existing = self.connect(sandbox_id)
            if existing is not None:
                return sandbox_id, False
        mounts = [
            {"name": "work", "subPath": str(game_id), "mountPath": SANDBOX_WORK_ROOT},
            {
                "name": "work",
                "subPath": f"{game_id}/input",
                "mountPath": SANDBOX_INPUT_ROOT,
                "readOnly": True,
            },
        ]
        kwargs: dict[str, Any] = {
            "template": self._template_for(mode),
            "timeout": self._timeout_seconds,
            "metadata": {"game_id": str(game_id), "x-mounts": json.dumps(mounts)},
            **self._kwargs(),
        }
        if envs:
            kwargs["envs"] = envs
        try:
            sandbox = Sandbox.create(**kwargs)
        except Exception as e:
            raise UpstreamError(f"沙盒创建失败：{e}") from e
        return sandbox.sandbox_id, True

    def renew(self, sandbox_id: str, *, timeout_seconds: int) -> bool:
        """把沙盒剩余租期设为 timeout_seconds；沙盒已失效时返回 False。"""
        sandbox = self.connect(sandbox_id)
        if sandbox is None:
            return False
        try:
            sandbox.set_timeout(timeout_seconds)
        except Exception:
            return False
        return True

    def run(
        self, sandbox_id: str, command: str, *, user: str = "root", timeout: int = 60
    ) -> tuple[int, str, str]:
        sandbox = self._require(sandbox_id)
        try:
            result = sandbox.commands.run(command, timeout=timeout, user=user)
        except CommandExitException as e:
            # e2b 对非 0 退出码抛异常；统一转成 (code, stdout, stderr) 返回
            return e.exit_code, e.stdout or "", e.stderr or ""
        except Exception as e:
            raise UpstreamError(f"沙盒命令执行失败：{e}") from e
        return result.exit_code, result.stdout or "", result.stderr or ""

    def write_file(self, sandbox_id: str, path: str, data: bytes) -> None:
        sandbox = self._require(sandbox_id)
        try:
            sandbox.files.write(path, data)
        except Exception as e:
            raise UpstreamError(f"沙盒文件写入失败：{path}") from e

    def read_file(self, sandbox_id: str, path: str) -> bytes | None:
        sandbox = self._require(sandbox_id)
        try:
            return bytes(sandbox.files.read(path, format="bytes"))
        except Exception:
            return None

    def wait_game_ready(self, sandbox_id: str, *, timeout_seconds: int) -> bool:
        """轮询沙盒内游戏服务 /api/health，直到就绪或超时。"""
        deadline = time.monotonic() + timeout_seconds
        while True:
            try:
                code, _, _ = self.run(sandbox_id, GAME_SERVER_HEALTH_COMMAND, timeout=10)
            except UpstreamError:
                code = 1
            if code == 0:
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(1)

    def preview_url(self, sandbox_id: str, *, mode: str) -> str:
        """按沙盒模式返回预览地址（browser=NoVNC，lite=游戏直连）。"""
        sandbox = self._require(sandbox_id)
        token = str(sandbox._envd_access_token)  # AGS 未暴露公开取址
        if mode == SANDBOX_MODE_BROWSER:
            host = sandbox.get_host(SANDBOX_NOVNC_PORT)
            return (
                f"https://{host}/novnc/vnc.html"
                f"?access_token={token}&path=websockify%3Faccess_token%3D{token}"
                f"&autoconnect=1&resize=scale"
            )
        if mode == SANDBOX_MODE_LITE:
            host = sandbox.get_host(GAME_SERVER_PORT)
            return f"https://{host}/?access_token={token}&dev=1"
        raise UpstreamError(f"未知沙盒模式：{mode}")

    def kill(self, sandbox_id: str) -> None:
        sandbox = self.connect(sandbox_id)
        if sandbox is not None:
            try:
                sandbox.kill()
            except Exception:
                pass
