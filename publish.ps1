# Publishes the project to your own GitHub account and uploads the installer.
Set-Location $PSScriptRoot
function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Host "Failed: $what" -ForegroundColor Red; exit 1 } }

foreach ($tool in "git", "gh", "python") {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { Write-Host "Install $tool first."; exit 1 }
}
gh auth status; Check "not signed in. Run: gh auth login"
$user = gh api user --jq .login; Check "reading your GitHub user"
$id = gh api user --jq .id; Check "reading your GitHub id"
$repo = "$user/mst-clicker"
$version = (Select-String -Path mst\version.py -Pattern 'VERSION = "([\d.]+)"').Matches[0].Groups[1].Value

# point the in-app update check at this repository
(Get-Content mst\version.py) -replace '^UPDATE_URL = .*', "UPDATE_URL = `"https://raw.githubusercontent.com/$repo/main/version.json`"" | Set-Content mst\version.py -Encoding ascii
"{`"version`": `"$version`", `"url`": `"https://github.com/$repo/releases/latest/download/MSTClicker-Setup.exe`"}" | Set-Content version.json -Encoding ascii

cmd /c build.bat; Check "build"

if (-not (Test-Path .git)) { git init -b main; Check "git init" }
if (-not (git config user.name)) { git config user.name $user }
if (-not (git config user.email)) { git config user.email "$id+$user@users.noreply.github.com" }
git add .; Check "git add"
git commit -m "MST Clicker $version"; Check "git commit"
gh repo create $repo --public --source . --push --description "Minimal black and white auto clicker for Windows, by MST Team"; Check "creating the repository"
gh release create "v$version" release\MSTClicker-Setup.exe --title "MST Clicker $version" --notes "Windows 10/11 installer (English, Turkish, Russian)."; Check "creating the release"
Write-Host "Published: https://github.com/$repo" -ForegroundColor Green
