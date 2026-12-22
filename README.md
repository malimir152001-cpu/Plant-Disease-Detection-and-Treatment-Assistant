# PlantCare AI for Vercel

This is the deployment edition of your Flask project. Keep the original Keras project on your Mac for training and local SQLite use. You can deploy this folder directly without a GitHub repository.

## Mac se deploy karne ka tareeqa

1. Download the ZIP to Downloads. Extract it once. Open the folder containing app.py and vercel.json in VS Code. Open Terminal → New Terminal.
2. Run the following commands one by one. If node or npx is missing, install the macOS LTS package from https://nodejs.org/ and reopen the terminal. Homebrew is optional.

```bash
node -v
npx --yes vercel@latest login
npx --yes vercel@latest deploy --prod
```

3. Sign in through the Vercel browser prompt using your own account. Keep credentials and one-time codes private. For a fresh deployment, choose your own scope, select a new project and use a lowercase name such as plantcare-ai-demo. Use the current directory ./ and the Flask preset. Keep the automatic build settings. If you have already linked this folder, reuse the existing project.
4. Wait for Ready. Open the production domain displayed by Vercel. Check the link in a private window on another device before sharing it with your instructor. If Vercel asks for a login, check the production domain and deployment protection settings.
5. Further deployments from the same linked folder only need the deploy command. Your Mac can be switched off after a successful deployment.

## Live checks

- Open /api/status on the production domain. Look for model_files_present set to true and total_classes equal to 38. This only verifies file presence.
- Upload a clear leaf and select Analyze Plant. Check the top three labels, symptoms, care information and three Grad-CAM images. The first analysis can take longer while the models load.
- Upload a building and an apple fruit. Each should show “Only leaf images can be checked.” A model can make mistakes. The 97.57% accuracy applies to disease classification on the retained test set, not the separate leaf checker.
- Open Prediction History, refresh, and verify the accepted and rejected sections. Open Model Evaluation and check all four charts.

## Storage

The default mode requires no cloud database or API key. The browser keeps up to 100 combined results with small thumbnails in localStorage. Entries are specific to the browser profile and domain. Clearing site data erases the entries. Different people sharing the same browser profile share its history. The browser history is shown on /history and is not stored by /api/history.

Optional PostgreSQL mode uses a database that supports standard PostgreSQL connections. Connect a provider such as Neon through Vercel Storage or enter its pooled TLS connection string as a private production environment variable named DATABASE_URL. POSTGRES_URL also works. Redeploy. /api/status should then show history_mode as postgres. The first use creates plantcare_history_v1, so the database role needs permission to create the table and index. The API stores only thumbnails and record data. It scopes access to a random HTTP-only browser cookie that expires after 90 days. Losing the cookie disconnects the records without deleting the stored rows. Delete records before clearing cookies. No account sync or automatic migration of existing browser or SQLite records is included.

Uploads and heatmaps are processed in memory. The full images are not saved on the server. The picker accepts JPG, PNG and WEBP images up to 10 MiB. It compresses large photos in the browser to fit Vercel's request limit. Direct API clients should send under 4 MB using the multipart field image. Avoid sensitive photos. This is an educational demo. If shared widely, set usage alerts and consider rate limits.

## Implementation and checks

The trained weights came from the uploaded plant_model.keras. The MobileNetV2 feature extractor is in model/mobilenet.onnx. The trained classification layers are in model/head.npz. predict.py performs the same scaling, pooling, normalization, dense layers and softmax. gradcam.py computes the exact gradient of the selected logit through the classification head and averages over 49 spatial positions. The original training metrics and plots are preserved. The runtime does not import TensorFlow.

During local verification the deployed classifier and original Keras model selected the same top class on all 23 comparison inputs before applying the leaf filter. Maximum absolute probability difference was below 0.000007. Maximum absolute normalized Grad-CAM difference was below 0.000020. The integrated route accepted 9 leaf samples and rejected 14 other examples. This small check is not a new accuracy estimate. Browser history, thumbnail deletion, charts and PostgreSQL isolation were also tested locally. The hosted deployment still needs the checks above.

To regenerate the model for this exact architecture, keep your original .keras file outside this directory. Use a separate Python 3.12 environment with tensorflow-cpu 2.21.0 on Linux, keras 3.15.1, onnx 1.20.1 and matplotlib. Running python tools/export_keras.py /path/to/plant_model.keras overwrites the two inference artifacts. It is unnecessary for deployment. Keep the corresponding class order unchanged.

## Official guides

- https://vercel.com/docs/frameworks/backend/flask
- https://vercel.com/docs/cli/login
- https://vercel.com/docs/cli/deploy
- https://vercel.com/docs/storage
