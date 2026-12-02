import * as React from "react";
import { LoaderCircle, Plus } from "lucide-react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router";
import { toast } from "sonner";

import { createGame, type SandboxMode } from "@/api/games";
import { ApiError } from "@/api/client";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message;
  if (error instanceof TypeError) return "无法连接服务器，请确认服务已启动";
  return "创建失败，请稍后重试";
}

function ModeOption({
  title,
  description,
  selected,
  disabled,
  recommended,
  onSelect,
}: {
  title: string;
  description: string;
  selected: boolean;
  disabled: boolean;
  recommended?: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      aria-pressed={selected}
      disabled={disabled}
      onClick={onSelect}
      className={cn(
        "flex flex-col items-start gap-1 rounded-lg border p-3 text-left transition-colors",
        selected ? "border-primary bg-primary/5" : "hover:bg-muted/50",
      )}
    >
      <span className="flex items-center gap-2 text-sm font-medium">
        {title}
        {recommended && <Badge variant="secondary">推荐</Badge>}
      </span>
      <span className="text-muted-foreground text-xs">{description}</span>
    </button>
  );
}

export function NewGameDialog({
  open,
  onOpenChange,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const [name, setName] = React.useState("");
  const [sandboxMode, setSandboxMode] = React.useState<SandboxMode>("lite");
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (input: { name: string; mode: SandboxMode }) =>
      createGame(input.name, input.mode),
    onSuccess: (game) => {
      void queryClient.invalidateQueries({ queryKey: ["games"] });
      toast.success("游戏已创建");
      onOpenChange(false);
      setName("");
      setSandboxMode("lite");
      navigate(`/games/${game.game_id}`);
    },
    onError: (error) => {
      toast.error(errorMessage(error));
    },
  });

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (mutation.isPending) return;
    mutation.mutate({ name: name.trim(), mode: sandboxMode });
  };

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        if (mutation.isPending) return;
        onOpenChange(next);
      }}
    >
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>新建游戏</DialogTitle>
          <DialogDescription>
            创建后会初始化该游戏的工作区与数据库，然后进入对话开始生成。
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <Label htmlFor="game-name">游戏名称</Label>
            <Input
              id="game-name"
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="留空则使用「未命名游戏」"
              maxLength={64}
              autoFocus
              disabled={mutation.isPending}
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label>沙盒模式</Label>
            <div className="grid gap-2">
              <ModeOption
                title="轻量模式"
                description="游戏直接在你的浏览器中打开：启动快、画质好、资源占用低。"
                selected={sandboxMode === "lite"}
                disabled={mutation.isPending}
                recommended
                onSelect={() => setSandboxMode("lite")}
              />
              <ModeOption
                title="标准模式"
                description="沙盒内自带浏览器，通过远程桌面预览：兼容旧流程，资源占用较高。"
                selected={sandboxMode === "browser"}
                disabled={mutation.isPending}
                onSelect={() => setSandboxMode("browser")}
              />
            </div>
            <p className="text-muted-foreground text-xs">沙盒模式创建后不可切换。</p>
          </div>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              disabled={mutation.isPending}
            >
              取消
            </Button>
            <Button type="submit" disabled={mutation.isPending}>
              {mutation.isPending && <LoaderCircle className="animate-spin" />}
              <Plus />
              创建
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
