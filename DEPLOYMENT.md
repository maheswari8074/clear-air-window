# Deployment Guide

This guide walks you through deploying Clear Air Window to AWS.

## Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** installed and configured
3. **AWS SAM CLI** installed ([installation guide](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html))
4. **Python 3.12** installed
5. **Node.js 20+** installed
6. **OpenAQ API Key** (free from https://openaq.org/)

## Step 1: Store OpenAQ API Key

Store your API key securely in AWS Systems Manager Parameter Store:

```bash
aws ssm put-parameter \
  --name "/clearairwindow/openaq-api-key" \
  --value "your_openaq_api_key_here" \
  --type "SecureString" \
  --region us-east-1
```

**Important**: Replace `your_openaq_api_key_here` with your actual API key.

## Step 2: Deploy Backend with SAM

### First-time Deployment

```bash
# Build Lambda packages
sam build

# Deploy with guided prompts
sam deploy --guided
```

You'll be prompted for:
- **Stack Name**: `clearairwindow` (or your preferred name)
- **AWS Region**: `us-east-1` (or your preferred region)
- **Environment**: `dev` or `prod`
- **Confirm changes**: Y
- **Allow SAM CLI IAM role creation**: Y
- **Disable rollback**: N (keep rollback enabled)
- **Save arguments to samconfig.toml**: Y

### Subsequent Deployments

After the first deployment, simply run:

```bash
sam build
sam deploy
```

SAM will use the saved configuration from `samconfig.toml`.

### Deployment Outputs

After successful deployment, note these outputs:
- **ApiUrl**: Your API Gateway endpoint (needed for frontend)
- **GroundsTableName**: DynamoDB table name
- **StationsTableName**: DynamoDB table name
- **ReadingsTableName**: DynamoDB table name

Example output:
```
Outputs:
  ApiUrl: https://abc123xyz.execute-api.us-east-1.amazonaws.com/dev
  GroundsTableName: clearairwindow-grounds-dev
```

## Step 3: Seed Ground Data

Populate the grounds table with cricket ground coordinates:

```bash
python scripts/seed-grounds.py clearairwindow-grounds-dev
```

Replace `clearairwindow-grounds-dev` with your actual table name from the outputs.

Expected output:
```
✓ Inserted: Arun Jaitley Stadium (Feroz Shah Kotla)
✓ Inserted: Jawaharlal Nehru Stadium
✓ Inserted: Siri Fort Sports Complex
✓ Inserted: Delhi University Cricket Ground
✓ Inserted: Shaheed Vijay Singh Pathik Stadium

Seeded 5/5 grounds successfully
```

## Step 4: Test the Backend

Wait 30 minutes for the first EventBridge trigger, or manually invoke the ingest Lambda:

```bash
aws lambda invoke \
  --function-name clearairwindow-ingest-dev \
  --region us-east-1 \
  response.json

cat response.json
```

Test the API endpoint:

```bash
python scripts/test-api.py https://your-api-url.execute-api.us-east-1.amazonaws.com/dev
```

Replace with your actual API URL from Step 2 outputs.

Expected output:
```
Testing: https://abc123xyz.execute-api.us-east-1.amazonaws.com/dev/recommendations
------------------------------------------------------------
Status Code: 200
Response Time: 1.23s

✓ API is working!

Grounds returned: 5

1. Arun Jaitley Stadium (Feroz Shah Kotla)
   PM2.5: 85 µg/m³
   Confidence: 87% (high)
   Staleness: fresh
   Best window: 2026-12-20T07:00:00Z
```

## Step 5: Deploy Frontend to Amplify

### Option A: AWS Amplify Console (Recommended)

1. Go to [AWS Amplify Console](https://console.aws.amazon.com/amplify/)
2. Click **New app** > **Host web app**
3. Choose **GitHub** and authorize
4. Select your repository: `clear-air-window`
5. Configure build settings:
   - **App name**: `clear-air-window`
   - **Branch**: `main`
   - **Build command**: `npm run build`
   - **Base directory**: `frontend`
   - **Output directory**: `dist`
6. Add environment variable:
   - **Key**: `VITE_API_URL`
   - **Value**: Your API Gateway URL from Step 2 (without trailing slash)
7. Click **Save and deploy**

Amplify will build and deploy automatically. The process takes 3-5 minutes.

### Option B: Local Build + Manual Deploy

Build the frontend locally:

```bash
cd frontend
npm install

# Create .env file
echo "VITE_API_URL=https://your-api-url.execute-api.us-east-1.amazonaws.com/dev" > .env

# Build
npm run build
```

Deploy the `dist/` folder to:
- **S3 + CloudFront**: Follow [AWS static site hosting guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html)
- **Vercel**: `vercel --prod`
- **Netlify**: `netlify deploy --prod`

## Step 6: Verify End-to-End

1. Open the deployed frontend URL (from Amplify or your hosting)
2. Verify ground cards appear with PM2.5 data
3. Check confidence badges show (high/medium/low)
4. Verify staleness badges show correct colors (fresh/ageing/stale)
5. Check recommendations appear with best practice windows
6. Test mobile responsive design (Chrome DevTools)

## Monitoring & Logs

### CloudWatch Logs

View Lambda logs:
```bash
# Ingest function logs
aws logs tail /aws/lambda/clearairwindow-ingest-dev --follow

# API function logs
aws logs tail /aws/lambda/clearairwindow-api-dev --follow
```

### DynamoDB Data

Check stored readings:
```bash
aws dynamodb scan \
  --table-name clearairwindow-readings-dev \
  --max-items 5
```

### EventBridge Rule Status

Verify scheduled rule is enabled:
```bash
aws events describe-rule --name <rule-name>
```

## Troubleshooting

### "No readings available"

**Cause**: EventBridge hasn't triggered yet, or ingest function failed.

**Solution**:
1. Manually invoke ingest Lambda (see Step 4)
2. Check CloudWatch logs for errors
3. Verify OpenAQ API key is correct in SSM

### "API Gateway 403 Forbidden"

**Cause**: CORS issue or IAM permissions.

**Solution**:
1. Verify CORS is enabled in SAM template
2. Check API Gateway CORS settings in AWS Console
3. Ensure frontend uses correct API URL

### "No grounds found in DynamoDB"

**Cause**: Grounds table not seeded.

**Solution**:
1. Run seed script again (Step 3)
2. Verify table name is correct
3. Check IAM permissions for seed script

### Frontend shows fallback data

**Cause**: API endpoint unreachable or returning errors.

**Solution**:
1. Check VITE_API_URL is set correctly
2. Test API endpoint directly with curl or browser
3. Check browser console for CORS errors

## Cleanup

To delete all AWS resources:

```bash
sam delete
```

This will:
- Delete all Lambda functions
- Delete all DynamoDB tables (data will be lost!)
- Delete API Gateway
- Delete EventBridge rule
- Delete IAM roles

**Note**: This does NOT delete:
- SSM parameters (delete manually)
- CloudWatch log groups (delete manually or wait for auto-deletion)
- Amplify app (delete from Amplify Console)

## Cost Estimate

Within AWS Free Tier:
- **Lambda**: 1M requests/month free (we use ~7,500/month)
- **DynamoDB**: 25 GB storage + 200M requests/month free
- **API Gateway**: 1M requests/month free
- **EventBridge**: Free for scheduled rules
- **Amplify**: 15 GB bandwidth/month free

**Expected cost**: $0.00/month (free tier)

After free tier expires (12 months):
- **Estimated**: ~$2.00/month

## Next Steps

1. Configure custom domain (Route 53 + ACM certificate)
2. Set up CloudWatch alarms for errors
3. Add more cricket grounds to config
4. Customize staleness and confidence thresholds
5. Add historical trend tracking

## Support

Issues? Check:
- [GitHub Issues](https://github.com/maheswari8074/clear-air-window/issues)
- [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [AWS Amplify Documentation](https://docs.amplify.aws/)
