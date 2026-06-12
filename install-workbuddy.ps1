$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$source = Join-Path $repoRoot "course-video-transcript-notes"
$targetRoot = Join-Path $env:USERPROFILE ".agents\skills"
$target = Join-Path $targetRoot "course-video-transcript-notes"

if (-not (Test-Path $source)) {
  Write-Host "没有找到 course-video-transcript-notes 文件夹。" -ForegroundColor Red
  Write-Host "请确认你已经完整下载并解压 GitHub 仓库。"
  Read-Host "按回车退出"
  exit 1
}

New-Item -ItemType Directory -Force -Path $targetRoot | Out-Null

if (Test-Path $target) {
  $backup = "$target.backup-$(Get-Date -Format yyyyMMdd-HHmmss)"
  Move-Item -Path $target -Destination $backup
  Write-Host "检测到旧版本，已备份到：$backup" -ForegroundColor Yellow
}

Copy-Item -Path $source -Destination $targetRoot -Recurse -Force

Write-Host ""
Write-Host "Workbuddy 版 skill 安装完成。" -ForegroundColor Green
Write-Host "下一步：运行 install-dependencies.ps1，然后重启 Workbuddy。"
Write-Host ""
Read-Host "按回车退出"
