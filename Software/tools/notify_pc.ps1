<#
.SYNOPSIS
  Alerte sur le PC : notification Windows (toast) + son, meme si la fenetre n'est pas au premier plan.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File notify_pc.ps1 -Titre "K1C" -Message "Probleme detecte" -Bips 3
#>
param(
  [string]$Titre = 'Alerte',
  [string]$Message = 'Evenement',
  [int]$Bips = 3
)

# Notification Windows (API WinRT disponible dans Windows PowerShell 5.1)
try {
  [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
  [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
  $esc = { param($s) [Security.SecurityElement]::Escape($s) }
  $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
  $xml.LoadXml("<toast scenario='reminder'><visual><binding template='ToastGeneric'><text>$(& $esc $Titre)</text><text>$(& $esc $Message)</text></binding></visual><audio src='ms-winsoundevent:Notification.Looping.Alarm' loop='false'/><actions><action content='OK' arguments='ok'/></actions></toast>")
  $appId = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
  [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($appId).Show([Windows.UI.Notifications.ToastNotification]::new($xml))
} catch {
  Write-Host "Toast impossible : $($_.Exception.Message)"
}

# Son systeme (au cas ou les notifications seraient en mode silencieux)
for ($i = 0; $i -lt $Bips; $i++) {
  [System.Media.SystemSounds]::Exclamation.Play()
  Start-Sleep -Milliseconds 700
}
