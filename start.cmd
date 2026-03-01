@echo off
chcp 65001 > nul
echo Starting 03_SpaceshipTitanic_CLS on port 8503...
cd /d "C:\Users\Yusuf\Veri Bilimi Projeleri\Homework\KagglePro_v2\03_SpaceshipTitanic_CLS"
streamlit run streamlit_app.py --server.port=8503 --server.headless false
pause
