Get-ChildItem dist\main\_internal -File | Where-Object { $_.Name -match '\.(png|ico|mp3)$' } | Select-Object Name, Length
