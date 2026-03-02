# 指定 PowerShell 执行命令
SHELL := powershell.exe
.SHELLFLAGS := -NoProfile -ExecutionPolicy Bypass -Command

# 路径变量
DIST_DIR := dist

# 编码设置（用 $$ 转义 $ 符号）
ENCODING_CMD := $$OutputEncoding = [console]::InputEncoding = [console]::OutputEncoding = New-Object System.Text.UTF8Encoding;

.PHONY: clean build run

clean:
	# 执行编码设置（确保 $ 被正确识别）
	$(ENCODING_CMD)
	Write-Host "清理构建产物..."
	if (Test-Path '$(DIST_DIR)') { Remove-Item '$(DIST_DIR)' -Recurse -Force -ErrorAction Ignore }
	if (Test-Path '$(DIST_DIR).zip') { Remove-Item '$(DIST_DIR).zip' -Force -ErrorAction Ignore }
	Write-Host "清理完成"

build: clean
	$(ENCODING_CMD)
	Write-Host "开始构建项目..."
	New-Item -ItemType Directory -Path '$(DIST_DIR)' -Force | Out-Null
	Copy-Item -Path *.py, app, requirements.txt, .env.example -Destination '$(DIST_DIR)' -Recurse -Force
	Get-ChildItem -Path '$(DIST_DIR)' -Include __pycache__, *.pyc -Recurse | Remove-Item -Recurse -Force -ErrorAction Ignore
	Compress-Archive -Path '$(DIST_DIR)\*' -DestinationPath '$(DIST_DIR).zip' -Force
	Write-Host "打包完成: $(DIST_DIR).zip"

run:
	$(ENCODING_CMD)
	$$env:PYTHONPATH = "E:\python\fat\fat_app_back"
	& venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8080