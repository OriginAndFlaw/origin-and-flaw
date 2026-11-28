# Run by Windows Task Scheduler at 22:30 Qatar every day (and with -Morning at 05:00): makes the publish workflow
# start on the minute (GitHub's own timer often runs 30-60 min late). If the PC is off, the GitHub timer still posts.
param([switch]$Morning)
$repo = Split-Path -Parent $PSScriptRoot
$file = if ($Morning) { "queue/go-morning.txt" } else { "queue/go.txt" }
git -C $repo pull -q --rebase
(Get-Date).ToUniversalTime().ToString("s") + "Z" | Set-Content -Encoding ascii "$repo\$file"
git -C $repo add $file
git -C $repo commit -qm "go: publish now$(if ($Morning) {' (morning)'})"
git -C $repo push -q
