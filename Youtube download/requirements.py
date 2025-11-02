import subprocess
import sys
import os
import shutil

def installer_dependances():
    """
    Installe les dépendances Python requises.
    """
    print("--- Installation des dépendances Python ---")
    
    # Liste des paquets Python à installer
    paquets = ['yt-dlp']
    
    for paquet in paquets:
        print(f"Installation de {paquet}...")
        try:
            # Utilise sys.executable pour garantir qu'on utilise le bon pip
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "--upgrade", paquet]
            )
            print(f"✅ {paquet} est installé ou à jour.\n")
        except subprocess.CalledProcessError:
            print(f"❌ ERREUR : N'a pas pu installer {paquet}.\n")
            sys.exit(1) # Quitte le script si l'installation échoue

def verifier_ffmpeg():
    """
    Vérifie si ffmpeg est accessible dans le PATH système
    ou s'il est présent dans le dossier local.
    """
    print("--- Vérification de FFmpeg ---")
    
    # shutil.which() cherche dans le PATH système
    ffmpeg_in_path = shutil.which("ffmpeg")
    
    # os.path.exists() cherche dans le dossier actuel
    ffmpeg_local = os.path.exists("ffmpeg.exe")

    if ffmpeg_in_path or ffmpeg_local:
        print("✅ FFmpeg est trouvé !")
        print("Vous êtes prêt à télécharger.\n")
    else:
        print("-----------------------------------------------------")
        print("⚠️  ATTENTION : FFmpeg est introuvable !")
        print("-----------------------------------------------------")
        print("Pour que le script fusionne la vidéo et l'audio en haute qualité,")
        print("vous DEVEZ télécharger 'ffmpeg.exe'.")
        print("\nInstructions :")
        print("1. Allez sur : https://www.gyan.dev/ffmpeg/builds/")
        print("2. Téléchargez 'ffmpeg-release-essentials.zip'")
        print("3. Dézippez-le.")
        print("4. Allez dans le dossier 'bin'.")
        print("5. Copiez 'ffmpeg.exe' et 'ffprobe.exe'.")
        print("6. Collez-les dans ce dossier (à côté de APP.py).")
        print("-----------------------------------------------------")

if __name__ == "__main__":
    print("Configuration de l'environnement pour APP.py...\n")
    installer_dependances()
    verifier_ffmpeg()
    print("Configuration terminée.")
    print("\nVous pouvez maintenant lancer l'application avec : python APP.py")