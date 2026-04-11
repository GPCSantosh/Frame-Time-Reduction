1. pip install seaborn
2. pip install scikit-learn
3. python -m venv venv
4. source venv/bin/activate
5. pip install fastapi uvicorn\[standard] python-multipart pillow open-clip-torch torch scikit-learn python-dotenv ffmpeg-python
6. mkdir -p app/api app/models app/services app/utils outputs
7. mkdir app/api, app/models, app/services, app/utils, outputs
8. touch app/\_\_init\_\_.py app/api/\_\_init\_\_.py
9. New-Item app/\_\_init\_\_.py, app/api/\_\_init\_\_.py -ItemType File -Force
10. New-Item app/api/routes\_preview.py, app/api/routes\_summary.py -ItemType File -Force
11. New-Item app/models/schemas.py, app/models/clip\_model.py -ItemType File -Force
12. New-Item app/services/frame\_extractor.py, app/services/sprite\_builder.py -ItemType File -Force
13. New-Item app/services/summarizer.py, app/utils/file\_utils.py -ItemType File -Force
14. New-Item main.py, requirements.txt, .env -ItemType File -Force
15. deactivate
16. python main.py
17. ffmpeg -version

