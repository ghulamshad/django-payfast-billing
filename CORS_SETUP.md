# CORS Setup Guide

This guide explains how to configure CORS (Cross-Origin Resource Sharing) to allow your frontend application (Next.js, React, Vue, etc.) to communicate with the Django PayFast Billing API.

## Why CORS is Needed

When your frontend runs on a different domain/port than your Django backend, browsers enforce CORS policies. You need to configure CORS to allow your frontend to make API requests.

## Option 1: Using django-cors-headers (Recommended)

### Step 1: Install django-cors-headers

```bash
pip install django-cors-headers
```

### Step 2: Add to INSTALLED_APPS

In your Django `settings.py`:

```python
INSTALLED_APPS = [
    # ... other apps
    'corsheaders',  # Add this
    'payfast_billing',
]
```

### Step 3: Add Middleware

**Important:** Add `CorsMiddleware` as high as possible in the middleware list:

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # Add this (high in the list)
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    # ... other middleware
]
```

### Step 4: Configure CORS Settings

#### For Development (Allow All Origins)

```python
# settings.py
CORS_ALLOW_ALL_ORIGINS = True  # Only for development!
```

#### For Production (Specific Origins)

```python
# settings.py
CORS_ALLOW_ALL_ORIGINS = False

CORS_ALLOWED_ORIGINS = [
    "https://yourfrontend.com",
    "https://www.yourfrontend.com",
    "http://localhost:3000",  # For local development
    "http://localhost:3001",
]

# Or use regex patterns
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^https://.*\.yourdomain\.com$",
]
```

### Step 5: Additional CORS Settings (Optional)

```python
# Allow credentials (cookies, authorization headers)
CORS_ALLOW_CREDENTIALS = True

# Allowed headers
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# Allowed methods
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# Cache preflight requests
CORS_PREFLIGHT_MAX_AGE = 86400  # 24 hours
```

## Option 2: Manual CORS Headers (Without django-cors-headers)

If you prefer not to use django-cors-headers, you can add CORS headers manually using Django middleware:

### Create Custom Middleware

```python
# middleware.py
class CorsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Allow all origins (for development)
        response['Access-Control-Allow-Origin'] = '*'
        
        # Or specific origins
        # origin = request.META.get('HTTP_ORIGIN')
        # if origin in ['http://localhost:3000', 'https://yourfrontend.com']:
        #     response['Access-Control-Allow-Origin'] = origin
        
        response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        
        return response
```

### Add to MIDDLEWARE

```python
MIDDLEWARE = [
    # ...
    'your_app.middleware.CorsMiddleware',  # Add this
    # ...
]
```

## Option 3: Using Django REST Framework

If you're using Django REST Framework, you can use `djangorestframework-cors`:

```bash
pip install djangorestframework-cors
```

```python
# settings.py
INSTALLED_APPS = [
    # ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    # ...
]

CORS_ALLOWED_ORIGINS = [
    "https://yourfrontend.com",
]
```

## Testing CORS

### Test with curl

```bash
# Test preflight request
curl -X OPTIONS http://localhost:8000/payfast/api/create/ \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type" \
  -v

# Should return:
# Access-Control-Allow-Origin: http://localhost:3000
# Access-Control-Allow-Methods: POST
# Access-Control-Allow-Headers: Content-Type
```

### Test from Browser Console

```javascript
// In browser console on your frontend
fetch('http://localhost:8000/payfast/api/status/12345/', {
  method: 'GET',
  headers: {
    'Content-Type': 'application/json',
  },
})
.then(response => response.json())
.then(data => console.log(data))
.catch(error => console.error('CORS Error:', error));
```

## Common Issues and Solutions

### Issue: "Access to fetch has been blocked by CORS policy"

**Solution:**
1. Make sure `CorsMiddleware` is added to `MIDDLEWARE`
2. Check that your frontend origin is in `CORS_ALLOWED_ORIGINS`
3. Verify the middleware is placed high in the middleware list

### Issue: "Preflight request doesn't pass"

**Solution:**
1. Add `OPTIONS` to `CORS_ALLOW_METHODS`
2. Ensure `CORS_ALLOW_HEADERS` includes all required headers
3. Check that `CORS_PREFLIGHT_MAX_AGE` is set

### Issue: "Credentials not allowed"

**Solution:**
```python
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    "https://yourfrontend.com",  # Must be specific, not '*'
]
```

## Production Recommendations

1. **Never use `CORS_ALLOW_ALL_ORIGINS = True` in production**
2. **Use specific origins in `CORS_ALLOWED_ORIGINS`**
3. **Use environment variables for allowed origins:**
   ```python
   import os
   
   CORS_ALLOWED_ORIGINS = os.environ.get(
       'CORS_ALLOWED_ORIGINS',
       'http://localhost:3000'
   ).split(',')
   ```
4. **Enable CORS only for API endpoints:**
   ```python
   CORS_URLS_REGEX = r'^/payfast/api/.*$'
   ```
5. **Use HTTPS in production**
6. **Monitor CORS errors in logs**

## Environment-Based Configuration

```python
# settings.py
import os

DEBUG = os.environ.get('DEBUG', 'False') == 'True'

if DEBUG:
    # Development: Allow all origins
    CORS_ALLOW_ALL_ORIGINS = True
else:
    # Production: Specific origins
    CORS_ALLOW_ALL_ORIGINS = False
    CORS_ALLOWED_ORIGINS = [
        "https://yourfrontend.com",
        "https://www.yourfrontend.com",
    ]
```

## Next.js Specific Notes

If you're using Next.js API routes as a proxy:

```typescript
// pages/api/payfast/create.ts
export default async function handler(req, res) {
  // Next.js API route handles CORS automatically
  // Make request to Django backend here
  const response = await fetch('http://django-backend/payfast/api/create/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(req.body),
  });
  
  const data = await response.json();
  res.json(data);
}
```

This way, your frontend calls Next.js API routes (same origin), and Next.js calls Django (server-to-server, no CORS needed).

## Summary

1. **Install django-cors-headers**: `pip install django-cors-headers`
2. **Add to INSTALLED_APPS**: `'corsheaders'`
3. **Add middleware**: `'corsheaders.middleware.CorsMiddleware'` (high in list)
4. **Configure origins**: Use `CORS_ALLOWED_ORIGINS` for production
5. **Test**: Verify CORS headers are present in responses

For more information, see: [django-cors-headers documentation](https://github.com/adamchainz/django-cors-headers)

