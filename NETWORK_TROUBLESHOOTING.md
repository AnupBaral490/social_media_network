# Audio Calls - Network Restricted Environment Guide

## Problem
Your network is blocking access to external CDNs (Content Delivery Networks) that host the Agora SDK.

## Solution Options

### Option 1: Try These CDNs (Fastest)
Some networks block specific CDNs but not others. The app now tries 4 different CDNs automatically:

1. **Official Agora CDN** - cdn-cdn.agora.io
2. **jsDelivr** - cdn.jsdelivr.net  
3. **unpkg** - unpkg.com
4. **esm.sh** - esm.sh

If one is blocked, the app tries the next automatically.

---

### Option 2: Disable VPN/Proxy (If using one)
- VPNs sometimes block CDN access
- Temporarily disable VPN and try again
- Some VPNs have split tunneling options

---

### Option 3: Check Firewall/Corporate Proxy
Ask your network administrator to whitelist:
- `cdn-cdn.agora.io`
- `cdn.jsdelivr.net`
- `unpkg.com`
- `esm.sh`

---

### Option 4: Use Different Network
Try accessing the app from:
- Mobile hotspot
- Different WiFi network
- Cellular data
- Coffee shop WiFi

---

### Option 5: Serve SDK Locally (For Advanced Users)

If all CDNs are blocked, you can serve the SDK locally:

#### Step 1: Install npm
Download and install Node.js from https://nodejs.org/

#### Step 2: Create local service
```bash
cd c:\Users\user\OneDrive\Desktop\mini-social-network
mkdir static\libs
cd static\libs
npm init -y
npm install agora-rtc-sdk-ng@4.x
```

#### Step 3: Copy SDK file
```bash
copy node_modules\agora-rtc-sdk-ng\AgoraRTCSDK-4.latest.js .
```

#### Step 4: Update Django settings
Edit `socialnetwork/settings.py`:
```python
# Add or update STATIC_URL
STATIC_URL = '/static/'
```

#### Step 5: Update template
Edit `chat/templates/chat/call_interface.html`, replace CDN loading section with:
```html
<script src="/static/libs/AgoraRTCSDK-4.latest.js"></script>
<script>
    window.agoraSDKLoaded = true;
</script>
```

#### Step 6: Restart Django
```bash
python manage.py runserver
```

---

### Option 6: Alternative Audio Solution

If your network severely restricts all CDNs, consider:
- **Simple Voice Messages** - Send audio files instead of live calls
- **Call Notifications** - Just notify users someone called, handle outside app
- **SIP Integration** - Integrate with company phone system

---

## Debugging Steps

1. **Open Browser Console** - Press F12
2. **Go to Network Tab**
3. **Click Call Button**
4. **Look for failed requests** (shown in red)
5. **Screenshot the errors**

Common errors:
- `ERR_BLOCKED_BY_CLIENT` - Browser/Extension blocking
- `ERR_FAILED` - Network/Firewall blocking
- `ERR_NAME_NOT_RESOLVED` - DNS/Network issue
- `403 Forbidden` - Proxy/Firewall restriction

---

## Test Connection

Check if CDNs are accessible:
```bash
# In PowerShell
Test-Connection cdn-cdn.agora.io -Count 1
Test-Connection cdn.jsdelivr.net -Count 1
Test-Connection unpkg.com -Count 1
```

---

## Still Not Working?

Try this diagnostic:
1. Visit: `http://localhost:8000/chat/test/`
2. Run the console tests (shown on page)
3. Share the results with us

---

## Enterprise/Corporate Users

If behind corporate firewall:
1. Ask IT to whitelist Agora CDN domains
2. Request proxy settings from IT
3. Check if company has VPN exceptions

---

**Last Resort:** Contact us with:
- Network type (corporate, ISP, home, etc)
- Error messages from browser console
- CDN test results

We can help configure a solution for your specific network setup.
