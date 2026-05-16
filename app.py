#!/usr/bin/env python3
"""
Top Subreddit Posts Aggregator

Fetches the top post from a list of subreddits and serves them via Flask.
"""

import os
import sqlite3
import time
from datetime import datetime, timedelta

import praw
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Config
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "placeholder_client_id")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "placeholder_client_secret")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "top-subreddit-posts/1.0 by Femirins")
CACHE_EXPIRY_HOURS = 6
SUBREDDITS = [
    "AskReddit", "funny", "gaming", "aww", "pics", "science", "worldnews", 
    "movies", "todayilearned", "Music", "videos", "news", "books", "EarthPorn", 
    "food", "DIY", "Art", "dataisbeautiful", "explainlikeimfive", "askscience", 
    "Jokes", "LifeProTips", "Showerthoughts", "mildlyinteresting", "technology", 
    "Futurology", "sports", "space", "Documentaries", "history", "philosophy", 
    "personalfinance", "Fitness", "travel", "photography", "gadgets", "nottheonion"
]

# Initialize Reddit
reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT
)

# Database setup
def init_db():
    conn = sqlite3.connect("top_posts.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS top_posts (
        subreddit TEXT PRIMARY KEY,
        post_id TEXT,
        title TEXT,
        url TEXT,
        score INTEGER,
        created_utc REAL,
        fetched_at REAL
    )
    """)
    conn.commit()
    conn.close()

init_db()


def fetch_top_post(subreddit):
    try:
        sub = reddit.subreddit(subreddit)
        top_post = next(sub.top(time_filter="week", limit=1))
        return {
            "subreddit": subreddit,
            "post_id": top_post.id,
            "title": top_post.title,
            "url": top_post.url,
            "score": top_post.score,
            "created_utc": top_post.created_utc,
            "fetched_at": time.time()
        }
    except Exception as e:
        print(f"Error fetching {subreddit}: {e}")
        return None


def cache_post(post):
    conn = sqlite3.connect("top_posts.db")
    c = conn.cursor()
    c.execute("""
    INSERT OR REPLACE INTO top_posts 
    (subreddit, post_id, title, url, score, created_utc, fetched_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        post["subreddit"], post["post_id"], post["title"], 
        post["url"], post["score"], post["created_utc"], post["fetched_at"]
    ))
    conn.commit()
    conn.close()


def get_cached_posts():
    conn = sqlite3.connect("top_posts.db")
    c = conn.cursor()
    c.execute("SELECT * FROM top_posts")
    rows = c.fetchall()
    conn.close()
    
    posts = []
    for row in rows:
        posts.append({
            "subreddit": row[0],
            "post_id": row[1],
            "title": row[2],
            "url": row[3],
            "score": row[4],
            "created_utc": row[5],
            "fetched_at": row[6]
        })
    return posts


def is_cache_valid(post):
    fetched_at = datetime.fromtimestamp(post["fetched_at"])
    return datetime.now() - fetched_at < timedelta(hours=CACHE_EXPIRY_HOURS)


@app.route("/api/posts", methods=["GET"])
def get_posts():
    cached_posts = get_cached_posts()
    posts_to_return = []
    
    for subreddit in SUBREDDITS:
        cached_post = next((p for p in cached_posts if p["subreddit"] == subreddit), None)
        if cached_post and is_cache_valid(cached_post):
            posts_to_return.append(cached_post)
        else:
            post = fetch_top_post(subreddit)
            if post:
                cache_post(post)
                posts_to_return.append(post)
    
    return jsonify(posts_to_return)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)