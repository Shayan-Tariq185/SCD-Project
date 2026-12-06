[CmdletBinding()]
param([ValidateSet('compose','k8s')][string]$Target='compose')
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
# Human-run HTTP check inside the existing verdict container; never external IO.
$scdCheck=@'
import json
import urllib.request
from urllib.error import HTTPError
from services.verdict.src.examples import example_request
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))

def post(path, payload, expected=200):
    req=urllib.request.Request('http://127.0.0.1:8000'+path,
        data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'})
    try:
        with opener.open(req,timeout=20) as response:
            assert response.status==expected
            return json.load(response)
    except HTTPError as failure:
        assert failure.code==expected, (path,failure.code)
        return json.load(failure)

raw=example_request().model_dump(mode='json')
baseline=post('/verdict',raw)
assert baseline['score']==70.5 and baseline['verdict']=='GO'
assert baseline['stability']=='BORDERLINE'
assert len(baseline['sensitivity']['scenarios'])==14
weight=next(s for s in baseline['sensitivity']['scenarios'] if s['id']=='weight:feasibility:minus20')
assert abs(weight['score']-69.86666666666667)<1e-9
improved=example_request().model_dump(mode='json')
improved['scores'][1]['score']=3
assert post('/verdict',improved)['score']==73.5
thin=post('/verdict',example_request(2).model_dump(mode='json'))
assert thin['verdict']=='INSUFFICIENT_EVIDENCE'
low=example_request().model_dump(mode='json')
for score in low['scores']:
    score['score']=3
proposal=post('/whatif',low)
assert proposal['status']=='FOUND' and proposal['minimum_in_declared_space'] is True
assert proposal['projected']['verdict']=='GO' and proposal['requires_rescoring'] is True
stale=example_request().model_dump(mode='json')
stale['versions']['config']='stale'
assert post('/verdict',stale,409)['code']=='CONFLICT'
assert post('/verdict',{'verdict':'GO'},422)['code']=='INVALID_INPUT'
print(json.dumps({'status':'PASS','phase':3,'engine':'m11-v1',
    'kind':'SYNTHETIC_ENGINE_HTTP_SMOKE_NOT_REAL_EVIDENCE_EVALUATION',
    'baseline_score':baseline['score'],'baseline_verdict':baseline['verdict'],
    'baseline_stability':baseline['stability'],'feasibility_minus20_score':weight['score'],
    'competition_plus1_score':73.5,'sensitivity_scenarios':14,
    'thin_evidence':'INSUFFICIENT_EVIDENCE','whatif':proposal['status'],
    'config_version':baseline['versions']['config'],'model_calls':0}))
'@
if ($Target -eq 'compose') {
    $scdOutput=docker compose exec -T verdict python -c $scdCheck
} else {
    $scdOutput=kubectl --context scd -n idea-validator exec deployment/verdict -- python -c $scdCheck
}
if ($LASTEXITCODE -ne 0) { throw 'Verdict HTTP check failed. Stop and keep its error output.' }
$scdSummary=($scdOutput -join "`n") | ConvertFrom-Json
if ($scdSummary.status -ne 'PASS') { throw 'Verdict check returned unexpected output' }
$scdSummary | Add-Member -NotePropertyName target -NotePropertyValue $Target
$scdSummary | Add-Member -NotePropertyName timestamp -NotePropertyValue ((Get-Date).ToUniversalTime().ToString('o'))
$scdJson=($scdSummary | ConvertTo-Json -Depth 10).Replace("`r`n","`n")+"`n"
[IO.File]::WriteAllText((Join-Path $scdRoot "docs/evidence/phase-03-verdict-$Target.json"),$scdJson,(New-Object Text.UTF8Encoding($false)))
Write-Output $scdJson
