# Launch checklist

**Done on Dec 26, 2026.** Kept as a record, and for setting the site up again somewhere else.

1. **Merge the pull request.** The build runs; the deploy is skipped while the repo is private.
2. **Make the repo public.** *Settings → General → Danger Zone → Change visibility.*
   The whole history becomes public. It holds no phone number.
3. **Turn on Pages.** *Settings → Pages → Source: GitHub Actions.* Then *Actions → Site →
   Run workflow* on `main`. When it finishes, set *Custom domain* to `luiscolontech.com` and save.
4. **Switch DNS in Cloudflare** for luiscolontech.com:
   - *Rules → Redirect Rules*: delete the rule that points at the previous CV.
   - *DNS → Records*: delete the two `192.0.2.1` records, then add the five in
     [`dns/records.yaml`](../dns/records.yaml), all **DNS only** (grey cloud).
5. **Turn on HTTPS.** Back in *Settings → Pages*, wait for "DNS check successful", then tick
   *Enforce HTTPS*. The certificate can take up to an hour.
6. **Protect `main`.** *Settings → Rulesets*: require a pull request and the `build`
   check, and block force pushes.

After launch:

- **Verify the domain** under your GitHub account's *Settings → Pages → Add a domain*, as for
  audioheavy.com, so no other account can claim it.
- **Analytics.** In Cloudflare Web Analytics add luiscolontech.com, choose the JS snippet, and put
  its token in `analytics_token` in `content/site.toml`.
