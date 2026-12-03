# Dockerfile example (Python)

A small Python web server (standard library only) to test a **Dockerfile** site. It shows the Python version, the
user it runs as, whether the filesystem is read-only, a visit counter, and whether `GREETING` and `DATABASE_URL`
are set.

## Test locally

```bash
docker build -t minipaas-dockerfile-example .
docker run --rm --read-only -p 8000:8000 minipaas-dockerfile-example
# open http://localhost:8000
```

## Deploy on mini-paas

A Dockerfile site needs a GitHub repository (the server builds no images itself).

1. Copy this folder into a new GitHub repository and push it.
2. In the panel: **New site**, choose the repository and type **Dockerfile**.
3. Under **Deployments**, copy the workflow to `.github/workflows/minipaas.yml` and add the deploy token as the
   repository secret `MINIPAAS_DEPLOY_TOKEN`. Commit and push: the workflow builds the image and the site goes live.

Things to try:

- **Environment variables:** set `GREETING`, then **Redeploy**: it shows on the page.
- **Persistent folder:** add `data`: the visit counter survives a new deploy (without it, it lives in memory).
- **Database:** add one under **Data**: `DATABASE_URL` shows as set.
- **Health:** `/health` returns `{"ok": true}`; the panel itself checks `/`.
