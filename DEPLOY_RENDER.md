# Deploying DataVault on Render (free plan)

The repository contains a `Dockerfile`, so Render builds and runs the same container used everywhere else.

1. Sign in at https://render.com with GitHub.
2. New + > Web Service > select the `DataVault` repository.
3. Settings:
   - Language: **Docker** (Render detects the Dockerfile)
   - Branch: `main`
   - Region: Singapore
   - Instance type: **Free**
   - Leave the build and start commands empty (the Dockerfile defines them)
   - Advanced > Health Check Path: `/health`
4. Create Web Service. The first build takes several minutes.
5. Open the `onrender.com` URL when the log says the service is live.

Notes
- Render redeploys automatically when you push to `main`. There is nothing to redeploy by hand.
- A free service sleeps after 15 minutes without visitors and wakes on the next request, which takes about a minute.
- The app reads at most 5 pages per PDF, which keeps memory within the free plan's 512 MB.
