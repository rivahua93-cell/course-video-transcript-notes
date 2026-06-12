$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$requirements = Join-Path $repoRoot "requirements.txt"

if (-not (Test-Path $requirements)) {
  Write-Host "没有找到 requirements.txt。请确认你已经完整下载并解压 GitHub 仓库。" -ForegroundColor Red
  Read-Host "按回车退出"
  exit 1
}

Write-Host "正在检查 Python..." -ForegroundColor Cyan
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
  Write-Host "没有检测到 Python。" -ForegroundColor Red
  Write-Host "请先安装 Python：https://www.python.org/downloads/windows/"
  Write-Host "安装时一定要勾选：Add python.exe to PATH"
  Read-Host "按回车退出"
  exit 1
}

Write-Host "正在升级 pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

Write-Host "正在安装课程整理需要的依赖，这一步可能需要几分钟..." -ForegroundColor Cyan
python -m pip install -r $requirements

Write-Host ""
Write-Host "依赖安装完成。" -ForegroundColor Green
Write-Host "下一步：重启 Codex 或 Workbuddy，然后开始整理课程视频。"
Write-Host ""
Read-Host "按回车退出"
