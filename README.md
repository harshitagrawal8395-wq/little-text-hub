# Little Text Hub

A simple student-project website with signup/login, Excel signup storage, sample navigation pages and a ₹1 Razorpay checkout.

## Run locally
1. Install Python 3.10+.
2. In this folder run: `pip install -r requirements.txt`
3. Run: `python app.py`
4. Open `http://127.0.0.1:5000`

Signup data is saved in `users.xlsx` in the app's working directory. Passwords are stored as secure hashes, not plain text.

## Enable Razorpay test payments
1. Create a Razorpay account and open the Test Mode dashboard.
2. Copy the Test Key ID and Test Key Secret.
3. Set environment variables `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`.
4. Log in to the website and click **Pay ₹1**. Use Razorpay's test payment details from its official test documentation. Test mode does not charge real money.

For real payments, complete Razorpay's account/KYC activation and use Live API keys. Never put the secret key in frontend code or commit it to GitHub.

## Publish on Render
1. Push this folder to a GitHub repository.
2. In Render, choose **New > Blueprint**, connect the repository and deploy using `render.yaml`.
3. In the Render service's Environment settings, add the Razorpay test keys.
4. Open the generated `onrender.com` URL.

**Important storage note:** Render's normal filesystem may be temporary. To retain the Excel signup file across redeploys/restarts, attach a persistent disk and set `EXCEL_FILE` to a path on that disk (for example `/var/data/users.xlsx`). For a classroom demo, use a persistent disk or download the workbook before the service is restarted. The workbook is stored on the server and is not automatically downloaded to visitors.
