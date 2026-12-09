# Landing page

Static page for the project: `index.html`, `style.css`, `app.js` (language switch and copy button), `favicon.svg`,
`og.png` (share image, rendered from `tools/og.html`). No build step, no external resource, no cookies.

- Texts: Portuguese lives in `index.html` (what crawlers read); English is the `EN` dictionary in `app.js`. Every
  `data-k` in the page needs an entry there (a test checks it).
- Numbers on the page (`data-fact`) are checked against the repository by `tests/test_site.py`.
- Preview: `python3 -m http.server -d site 8000`.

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
