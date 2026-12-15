<#
.SYNOPSIS
    Installs and links alif-agents-hub into Antigravity (and optionally Claude Code / shared .agents) on Windows.
    Uses NTFS directory junctions (no Admin rights required) for folders and copies/symlinks for individual files.
.EXAMPLE
    .\install.ps1
    .\install.ps1 -AllPlatforms
    .\install.ps1 -Copy
#>
[CmdletBinding()]
param(
    [switch]$AllPlatforms,
    [switch]$Copy
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$HomeDir  = $env:USERPROFILE
$AgyDir   = Join-Path $HomeDir ".gemini\config"
$BackupDir = Join-Path $HomeDir (".agents-backup-" + (Get-Date -Format "yyyyMMdd-HHmmss"))

function Ensure-Dir($Path) {
    if (-not (Test-Path $Path)) { New-Item -ItemType Directory -Path $Path -Force | Out-Null }
}

function Link-Folder($Source, $Target) {
    if (Test-Path $Target) {
        $item = Get-Item $Target -Force
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            cmd /c rmdir "`"$Target`"" | Out-Null
        } else {
            Ensure-Dir $BackupDir
            $rel = Split-Path $Target -Leaf
            Move-Item $Target (Join-Path $BackupDir $rel) -Force
            Write-Host "  [backup] Existing $Target -> $BackupDir\$rel" -ForegroundColor Yellow
        }
    }
    if ($Copy) {
        Copy-Item -Path $Source -Destination $Target -Recurse -Force
        Write-Host "  [copy]   $Target" -ForegroundColor Cyan
    } else {
        cmd /c mklink /J "`"$Target`"" "`"$Source`"" | Out-Null
        Write-Host "  [link]   $Target -> $Source" -ForegroundColor Green
    }
}

function Sync-AgentFiles($SourceDir, $TargetDir) {
    Ensure-Dir $TargetDir
    Get-ChildItem -Path $SourceDir -Filter "*.md" | ForEach-Object {
        $dst = Join-Path $TargetDir $_.Name
        Copy-Item -Path $_.FullName -Destination $dst -Force
        Write-Host "  [sync]   $dst" -ForegroundColor Green
    }
}

Write-Host "`n=== Installing alif-agents-hub (Antigravity) ===" -ForegroundColor Magenta
Ensure-Dir $AgyDir
Ensure-Dir (Join-Path $AgyDir "agents")
Ensure-Dir (Join-Path $AgyDir "plugins")
Ensure-Dir (Join-Path $AgyDir "skills")

# 1. Standalone agents
Sync-AgentFiles (Join-Path $RepoRoot "agents") (Join-Path $AgyDir "agents")

# 2. Custom plugins (junction each plugin folder so marketplace plugins in ~/.gemini/config/plugins remain untouched)
Get-ChildItem -Path (Join-Path $RepoRoot "plugins") -Directory | ForEach-Object {
    Link-Folder $_.FullName (Join-Path $AgyDir "plugins\$($_.Name)")
}

# 3. Core custom skills (junction each skill folder so other installed skills remain untouched)
Get-ChildItem -Path (Join-Path $RepoRoot "skills") -Directory | ForEach-Object {
    Link-Folder $_.FullName (Join-Path $AgyDir "skills\$($_.Name)")
}

# 4. MCP template (only if mcp_config.json doesn't exist yet)
$mcpDst = Join-Path $AgyDir "mcp_config.json"
if (-not (Test-Path $mcpDst)) {
    Copy-Item (Join-Path $RepoRoot "mcp_config.template.json") $mcpDst
    Write-Host "  [init]   Created $mcpDst from template" -ForegroundColor Cyan
}

if ($AllPlatforms) {
    Write-Host "`n=== Linking Cross-Platform Targets (Claude Code & ~/.agents) ===" -ForegroundColor Magenta
    $ClaudeDir = Join-Path $HomeDir ".claude"
    Ensure-Dir (Join-Path $ClaudeDir "agents")
    Ensure-Dir (Join-Path $ClaudeDir "skills")
    Sync-AgentFiles (Join-Path $RepoRoot "agents") (Join-Path $ClaudeDir "agents")
    Get-ChildItem -Path (Join-Path $RepoRoot "skills") -Directory | ForEach-Object {
        Link-Folder $_.FullName (Join-Path $ClaudeDir "skills\$($_.Name)")
    }

    $SharedAgents = Join-Path $HomeDir ".agents"
    Ensure-Dir (Join-Path $SharedAgents "skills")
    Get-ChildItem -Path (Join-Path $RepoRoot "skills") -Directory | ForEach-Object {
        Link-Folder $_.FullName (Join-Path $SharedAgents "skills\$($_.Name)")
    }
}

Write-Host "`nDone! Run 'git pull' inside $RepoRoot anytime to update all linked agents." -ForegroundColor Green
