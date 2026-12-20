param(
    [string]$ExpectedAccountId = "065494844228",
    [string]$Environment = "dev",
    [string]$Region = "us-east-1",
    [string]$ProjectTag = "ClinicBooking",
    [string]$OwnerTag = "TeamDomainApps",
    [string]$KmsKeyArn = "",
    [ValidateSet("true", "false")]
    [string]$CreateKmsKey = "false",
    [switch]$SkipAccountCheck,
    [switch]$SkipFrontendConfig
)

$ErrorActionPreference = "Stop"

# Refresh PATH in case AWS CLI / SAM CLI was installed in the current session
$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")

Write-Host "=== 1. Checking AWS Learner Lab session ===" -ForegroundColor Cyan
$identity = aws sts get-caller-identity --output json | ConvertFrom-Json
$currentAccount = $identity.Account
Write-Host "Current AWS Account: $currentAccount"

if (-not $SkipAccountCheck -and $ExpectedAccountId -and ($currentAccount -ne $ExpectedAccountId)) {
    throw "Account mismatch! Expected '$ExpectedAccountId' but current CLI credentials belong to '$currentAccount'. Update ~/.aws/credentials or pass -SkipAccountCheck."
}

$labRoleArn = aws iam get-role --role-name LabRole --query "Role.Arn" --output text
Write-Host "Using LabRole: $labRoleArn"

Write-Host "`n=== 2. Validating & Building SAM Template ===" -ForegroundColor Cyan
sam validate --template-file infra/template.yaml --region $Region
sam build --template-file infra/template.yaml

Write-Host "`n=== 3. Deploying stack clinic-$Environment ===" -ForegroundColor Cyan
$paramOverrides = @(
    "Environment=$Environment",
    "LabRoleArn=$labRoleArn",
    "ProjectTag=$ProjectTag",
    "OwnerTag=$OwnerTag",
    "CreateKmsKey=$CreateKmsKey"
)
if ($KmsKeyArn) {
    $paramOverrides += "KmsKeyArn=$KmsKeyArn"
}

sam deploy `
    --config-file infra/samconfig.toml `
    --config-env $Environment `
    --region $Region `
    --capabilities CAPABILITY_IAM `
    --no-confirm-changeset `
    --parameter-overrides $paramOverrides

Write-Host "`n=== 4. Reading Stack Outputs & Writing frontend/config.json ===" -ForegroundColor Cyan
$stackName = "clinic-$Environment"
$outputsJson = aws cloudformation describe-stacks --stack-name $stackName --region $Region --query "Stacks[0].Outputs" --output json | ConvertFrom-Json

$outputMap = @{}
foreach ($item in $outputsJson) {
    $outputMap[$item.OutputKey] = $item.OutputValue
    Write-Host ("{0} = {1}" -f $item.OutputKey, $item.OutputValue)
}

$apiUrl = $outputMap["ApiUrl"]
if (-not $SkipFrontendConfig) {
    $frontendConfig = [ordered]@{
        apiUrl = $apiUrl
        environment = $Environment
        region = $Region
        tableName = $outputMap["TableName"]
        notificationTopicArn = $outputMap["NotificationTopicArn"]
    }
    $frontendConfig | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 "frontend/config.json"
    Write-Host "Saved frontend/config.json" -ForegroundColor Green
} else {
    Write-Host "Skipped updating frontend/config.json" -ForegroundColor Yellow
}

Write-Host "`n=== 5. Smoke Testing GET /health ===" -ForegroundColor Cyan
$health = Invoke-RestMethod -Uri "$apiUrl/health"
$health | ConvertTo-Json -Depth 4
