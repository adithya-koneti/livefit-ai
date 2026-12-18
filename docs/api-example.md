# Example API flow

```powershell
$session = Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/sessions `
  -ContentType "application/json" `
  -Body '{"mode":"recorded","exercise":"bodyweight_squat"}'

$id = $session.id
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/v1/sessions/$id/analyze"
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/sessions/$id/analysis"
```
