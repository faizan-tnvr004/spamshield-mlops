#!/usr/bin/env bash
set -euo pipefail

registry=${IMAGE%%/*}
compose=$(base64 -w 0 deploy/compose.yaml)
read -r -d '' script <<EOF || true
set -eu
install -d -m 0755 /opt/spamshield
cd /opt/spamshield
printf '%s' '$compose' | base64 -d > compose.next.yaml
printf '%s\\n' 'SPAMSHIELD_IMAGE=$IMAGE' 'SPAMSHIELD_UI_BIND=0.0.0.0' > .env.next
aws ecr get-login-password --region '$AWS_REGION' | docker login --username AWS --password-stdin '$registry'
docker compose --env-file .env.next -f compose.next.yaml pull
if docker compose --env-file .env.next -f compose.next.yaml up -d --wait --wait-timeout 120; then
    mv compose.next.yaml compose.yaml
    mv .env.next .env
else
    if test -f compose.yaml && test -f .env; then
        docker compose up -d --wait --wait-timeout 120
    fi
    exit 1
fi
EOF

parameters=$(jq -n --arg script "$script" '{commands: [$script], executionTimeout: ["600"]}')
command_id=$(aws ssm send-command --instance-ids "$INSTANCE_ID" \
    --document-name AWS-RunShellScript --parameters "$parameters" \
    --query 'Command.CommandId' --output text)

for attempt in {1..78}; do
    status=$(aws ssm get-command-invocation --instance-id "$INSTANCE_ID" \
        --command-id "$command_id" --query Status --output text 2>/dev/null || true)
    case "$status" in
        Success) exit 0 ;;
        Failed|Cancelled|TimedOut)
            aws ssm get-command-invocation --instance-id "$INSTANCE_ID" --command-id "$command_id"
            exit 1 ;;
    esac
    sleep 10
done
echo "Deployment did not reach a terminal status in time." >&2
exit 1
