$env:LLM_BASE_URL = "https://api.deepseek.com/v1"
$env:LLM_MODEL = "deepseek-chat"
. "$PSScriptRoot\secrets.ps1"
python "$PSScriptRoot\helper.py"
