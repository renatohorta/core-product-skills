#!/usr/bin/env bash
# Publishes the landing page: creates/updates the CloudFormation stack, uploads site/ and invalidates the cache.
#
#   EXPECTED_ACCOUNT=<12-digit account id> AWS_PROFILE=<profile> bash site/deploy.sh
#
# Optional: ALT_DOMAIN_NAME (a second name, e.g. www.<domain>) and HOSTED_ZONE_ID (Route 53 zone: the stack then
#           creates the A/AAAA alias records itself), AWS_REGION (default us-east-1), STACK_NAME (default core-product-site),
#           DOMAIN_NAME and CERTIFICATE_ARN (ACM certificate in us-east-1) for a custom domain.
# It refuses to run unless the account you are logged into is EXPECTED_ACCOUNT.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REGION="${AWS_REGION:-us-east-1}"
STACK="${STACK_NAME:-core-product-site}"

IDENTITY_ARN="$(aws sts get-caller-identity --query Arn --output text)"
ACCOUNT="$(aws sts get-caller-identity --query Account --output text)"
echo "Logged in as: ${IDENTITY_ARN}"
echo "Account:      ${ACCOUNT}   Region: ${REGION}   Stack: ${STACK}"
if [[ -z "${EXPECTED_ACCOUNT:-}" ]]; then
  echo "Set EXPECTED_ACCOUNT to the account id this site must go to (it is not the company account)." >&2
  exit 1
fi
if [[ "${ACCOUNT}" != "${EXPECTED_ACCOUNT}" ]]; then
  echo "Wrong account: expected ${EXPECTED_ACCOUNT}, got ${ACCOUNT}. Nothing was changed." >&2
  exit 1
fi

aws cloudformation deploy --region "${REGION}" --stack-name "${STACK}" \
  --template-file "${HERE}/infra/template.yaml" \
  --parameter-overrides "DomainName=${DOMAIN_NAME:-}" "CertificateArn=${CERTIFICATE_ARN:-}" \
  "AlternateDomainName=${ALT_DOMAIN_NAME:-}" "HostedZoneId=${HOSTED_ZONE_ID:-}" \
  --no-fail-on-empty-changeset

out() { aws cloudformation describe-stacks --region "${REGION}" --stack-name "${STACK}" \
  --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
BUCKET="$(out BucketName)"; DIST="$(out DistributionId)"; URL="$(out SiteUrl)"

# Social previews need absolute URLs: write the real address into a copy, never into the repository.
BUILD="$(mktemp -d)"; trap 'rm -rf "${BUILD}"' EXIT
rsync -a --exclude infra --exclude tools --exclude deploy.sh --exclude README.md "${HERE}/" "${BUILD}/"
sed -i.bak "s#content=\"og.png\"#content=\"${URL}/og.png\"#g" "${BUILD}/index.html" && rm -f "${BUILD}/index.html.bak"

aws s3 sync "${BUILD}/" "s3://${BUCKET}/" --delete --exclude "*.html" --cache-control "public, max-age=86400"
aws s3 sync "${BUILD}/" "s3://${BUCKET}/" --exclude "*" --include "*.html" --cache-control "no-cache"
aws cloudfront create-invalidation --distribution-id "${DIST}" --paths "/*" --query "Invalidation.Id" --output text

echo "Done: ${URL}"
