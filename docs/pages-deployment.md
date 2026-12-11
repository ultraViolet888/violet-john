# Pages deployment and asset caching

The Pages workflow builds a separate static artifact. Local CSS and JavaScript references in root HTML files receive a SHA-256 content version as a query parameter. Unchanged files retain their URLs. Source HTML and the public site address remain unchanged.

After merging the workflow, open repository Settings → Pages → Build and deployment → Source and choose GitHub Actions. Run the "Build and deploy versioned Pages" workflow from main using Actions → Run workflow. Check the deployment and confirm the HTML references contain version parameters. The browser must obtain fresh HTML before it discovers changed assets.

Pull requests run the build and tests but do not deploy. To roll back, switch Pages back to Deploy from a branch (main, / root). No generated files are committed to main.

The build publishes root static web files plus assets/ and docs/. If adding a new public directory or file type, update the build allowlist as needed.
