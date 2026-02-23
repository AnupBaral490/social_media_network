# Audio Call Setup Guide - Agora Integration

## Getting Your Agora App ID (5 minutes)

### Step 1: Create Agora Account
1. Go to [Agora Console](https://console.agora.io/)
2. Click **"Sign Up"** button
3. Create account with your email
4. Verify your email

### Step 2: Create a Project
1. After login, go to **"Projects"** in the left sidebar
2. Click **"Create"** button
3. Fill in:
   - **Project Name:** `mini-social-network` (or any name)
   - **Use case:** Select **"Real-Time Communication"**
   - **Preferred Region:** Select your region
4. Click **"Create"**

### Step 3: Get Your App ID
1. In the **Projects** list, find your project
2. Click on it to open details
3. Copy the **App ID** (you'll see it immediately)
4. Keep it safe!

### Step 4: Add to Django Settings
1. Open `socialnetwork/settings.py`
2. Find this section:
   ```python
   # Agora Configuration
   AGORA_APP_ID = 'YOUR_AGORA_APP_ID'
   AGORA_APP_CERTIFICATE = 'YOUR_AGORA_APP_CERTIFICATE'
   ```

3. Replace `YOUR_AGORA_APP_ID` with your actual App ID:
   ```python
   AGORA_APP_ID = 'abc123xyz789...'  # Your actual ID
   ```

4. Save the file

### Step 5: Test Audio Calls
1. Start your Django server: `python manage.py runserver`
2. Go to chat with a friend
3. Click the **"Call"** button (phone icon)
4. Audio call interface will open
5. Share the room with another user to test

---

## Free Tier Limits

✅ **You get:**
- 10,000 minutes/month free
- HD audio quality
- Unlimited users
- No credit card required

---

## Features Included

✅ Call initiation
✅ Real-time audio streaming via Agora  
✅ Mute/Unmute mic
✅ Speaker control
✅ Call timer
✅ Call history tracking
✅ Professional UI

---

## Troubleshooting

### "App ID not found" error
- Check that you copied the App ID correctly
- Make sure there are no extra spaces
- Restart Django server after changing settings

### Audio not working
- Check browser microphone permissions
- Make sure both users are friends
- Check Agora console for any issues

### Call doesn't connect
- Verify both users are in the same network (Agora)
- Check browser console for errors (F12)
- Make sure App ID is correct

---

## Security Notes

⚠️ **Important:**
- In production, generate proper access tokens using App Certificate
- Never share your App ID publicly
- Consider environment variables for storing App ID safely

See: [Agora Authentication Documentation](https://docs.agora.io/en/Real-time-communication/product_unified_rtc?platform=Web)
