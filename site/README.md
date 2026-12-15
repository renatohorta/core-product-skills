# Landing page

The page itself is `landing/` (TanStack Start, React, Tailwind; fonts self-hosted, no external resource, no cookies).
It is prerendered to static files. This folder holds what is published around it: the deck, `og.png` (share image,
rendered from `tools/og.html`), and the hosting (`infra/`, `deploy.sh`).

- Numbers and skill lists on the page are checked against the repository by `tests/test_site.py`.
- Preview: `cd landing && npm install && npm run dev`.
- The page has inline scripts (React hydration, theme). `tools/csp_hashes.py` hashes them and `deploy.sh` puts the
  hashes in the CSP (`ScriptHashes`), so the policy never needs `'unsafe-inline'` for scripts.

## Presentation deck

`deck/` is the slide deck (24 slides, PT-BR): lifecycle flows, document templates, bug management, Jira x GitHub, pilot plan.
Open `deck/index.html` (arrows to navigate, `F` full screen, `P` print) or read `deck/core-product-skills.pdf`. It carries no
company data, and its GitHub-board slide is marked "em construção" until `cp-backlog --github` exists.

## Hosting (AWS, personal account)

`infra/template.yaml` is a CloudFormation stack: a **private** S3 bucket behind CloudFront (HTTPS only, origin access
control, CSP and the usual security headers). Cost at this scale is cents per month (CloudFront free tier covers 1 TB).

```bash
export AWS_PROFILE=<your personal profile>
EXPECTED_ACCOUNT=<12-digit personal account id> bash site/deploy.sh
```

The script prints the account it is logged into and stops unless it equals `EXPECTED_ACCOUNT`. For a custom domain,
request an ACM certificate in `us-east-1`, then pass `DOMAIN_NAME` and `CERTIFICATE_ARN` and create a CNAME to the
`DistributionDomain` output. To remove everything: empty the bucket, then `aws cloudformation delete-stack`.
