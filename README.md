# Top Subreddit Posts Aggregator

Fetches and displays the top post from a list of subreddits, updated every 6 hours.

![Screenshot](https://i.imgur.com/placeholder.png)

## Features
- Aggregates the top post from 30+ popular subreddits
- Caches results to avoid rate limits
- Simple static frontend
- Easy to deploy

## How to Use

### 1. Get Reddit API Credentials
1. Go to [Reddit App Preferences](https://www.reddit.com/prefs/apps)
2. Click "Create App" or "Create Another App"
3. Select "script" type
4. Set redirect URI to `http://localhost:8080`
5. Note your `client_id` (under the app name) and `client_secret`

### 2. Run the App
```bash
# Clone the repo
cd ~/projects/top-subreddit-posts

# Set up virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set credentials as environment variables
export REDDIT_CLIENT_ID="your_client_id"
export REDDIT_CLIENT_SECRET="your_client_secret"

# Run the app
python app.py
```

### 3. Open in Browser
Visit [http://localhost:5000](http://localhost:5000)

## Deployment
- Deploy to any VPS with Python support
- Use `gunicorn` for production:
  ```bash
  pip install gunicorn
  gunicorn -w 4 -b 0.0.0.0:5000 app:app
  ```
- Set up a reverse proxy (Nginx, Caddy) for HTTPS

## License
MIT