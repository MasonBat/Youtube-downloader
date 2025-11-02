import tkinter as tk
from tkinter import ttk  # Pour de plus beaux widgets
from tkinter import scrolledtext # Pour la zone de log
import yt_dlp
import threading
import sys

class DownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Téléchargeur Vidéo & Audio")
        self.root.geometry("700x550") # Fenêtre un peu plus haute

        self.current_filename = ""

        # --- Configuration des widgets ---

        # Frame pour l'URL
        self.frame_url = ttk.Frame(self.root, padding="10")
        self.frame_url.pack(fill='x')

        self.label_url = ttk.Label(self.frame_url, text="Lien YouTube (Vidéo ou Playlist) :")
        self.label_url.pack(side='left', padx=5)

        self.url_var = tk.StringVar()
        self.entry_url = ttk.Entry(self.frame_url, textvariable=self.url_var, width=70)
        self.entry_url.pack(side='left', fill='x', expand=True)

        # --- NOUVEAU : Choix du format (Audio/Vidéo) ---
        self.format_frame = ttk.LabelFrame(self.root, text="Type de format", padding="10")
        self.format_frame.pack(fill='x', padx=10, pady=5)
        
        self.format_var = tk.StringVar(value="video") # 'video' par défaut

        self.radio_video = ttk.Radiobutton(
            self.format_frame,
            text="Vidéo (Meilleure qualité, fusionnée en .mp4)",
            variable=self.format_var,
            value="video"
        )
        self.radio_video.pack(anchor='w', pady=2)
        
        self.radio_audio = ttk.Radiobutton(
            self.format_frame,
            text="Audio (Meilleure qualité, converti en .mp3 avec métadonnées)",
            variable=self.format_var,
            value="audio"
        )
        self.radio_audio.pack(anchor='w', pady=2)


        # Bouton de téléchargement
        self.btn_telecharger = ttk.Button(
            self.root, 
            text="Télécharger", 
            command=self.demarrer_telechargement
        )
        self.btn_telecharger.pack(pady=10, fill='x', padx=10)

        # --- Barre de progression et statut ---
        self.status_label_var = tk.StringVar()
        self.status_label_var.set("Prêt.")
        
        self.status_label = ttk.Label(self.root, textvariable=self.status_label_var, anchor='center')
        self.status_label.pack(fill='x', padx=10)

        self.progress_bar = ttk.Progressbar(self.root, orient='horizontal', length=100, mode='determinate')
        self.progress_bar.pack(fill='x', padx=10, pady=5)


        # --- Zone de log pour les informations ---
        self.label_log = ttk.Label(self.root, text="Informations et progression :")
        self.label_log.pack(padx=10, anchor='w')

        self.log_area = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            height=15, 
            state='disabled' 
        )
        self.log_area.pack(pady=5, padx=10, fill='both', expand=True)

    def journal(self, message):
        """Ajoute un message à la zone de log de manière thread-safe."""
        def _ajouter_message():
            self.log_area.config(state='normal')
            self.log_area.insert(tk.END, message + "\n")
            self.log_area.see(tk.END)
            self.log_area.config(state='disabled')
        
        self.root.after(0, _ajouter_message)

    def update_progress(self, value, text):
        """Met à jour la barre de progression et le statut."""
        self.progress_bar['value'] = value
        self.status_label_var.set(text)

    def demarrer_telechargement(self):
        """Action du bouton : lance le téléchargement dans un thread."""
        url = self.url_var.get()
        if not url:
            self.journal("ERREUR : Veuillez entrer une URL.")
            return

        self.btn_telecharger.config(state='disabled', text="Téléchargement en cours...")
        self.log_area.config(state='normal')
        self.log_area.delete('1.0', tk.END)
        self.log_area.config(state='disabled')
        self.update_progress(0, "Initialisation...")
        self.current_filename = "" 

        self.journal(f"Recherche de la vidéo/playlist : {url}")
        self.journal(f"Format choisi : {self.format_var.get()}")

        t = threading.Thread(target=self.tache_telechargement, args=(url,))
        t.start()

    def mon_hook_progression(self, d):
        """Hook appelé par yt-dlp pendant le téléchargement."""
        status = d.get('status')
        
        if status == 'downloading':
            filename = d.get('filename', '')
            percent_str = d.get('_percent_str', '0%').strip()
            speed_str = d.get('_speed_str', 'N/A').strip()
            eta_str = d.get('_eta_str', 'N/A').strip()
            
            try:
                percent_float = float(percent_str.replace('%', ''))
            except ValueError:
                percent_float = 0

            status_text = f"{percent_str} à {speed_str} (ETA: {eta_str})"

            if filename != self.current_filename:
                self.current_filename = filename
                self.journal(f"\n--- Téléchargement de : {filename} ---")

            self.root.after(0, self.update_progress, percent_float, status_text)

        elif status == 'finished':
            # Modifié pour être générique (fusion OU conversion)
            status_text = "Post-traitement (fusion/conversion)..."
            self.root.after(0, self.update_progress, 100, status_text)
            self.journal(f"Terminé : {d.get('filename', '')}")
            self.journal("Démarrage du post-traitement (Fusion ou Conversion MP3)...")
        
        elif status == 'error':
            self.journal("ERREUR lors du téléchargement.")

    def tache_telechargement(self, url):
        """La fonction de téléchargement qui s'exécute dans le thread."""
        try:
            download_type = self.format_var.get()

            # Options communes aux deux types
            common_opts = {
                'progress_hooks': [self.mon_hook_progression],
                'proxy': '',          # Garde le correctif de proxy
                'ignoreerrors': True, # Pour les playlists
                'add_metadata': True, # Ajoute les métadonnées
                'writethumbnail': True, # Télécharge la miniature (pour la pochette)
                
                # Le nom du fichier. %(ext)s sera .mp4 ou .mp3
                'outtmpl': '%(playlist_index)s - %(title)s.%(ext)s' if 'playlist' in url else '%(title)s.%(ext)s',
            }
            
            ydl_opts = {}

            if download_type == 'video':
                # Options pour la Vidéo (meilleure qualité)
                ydl_opts = common_opts.copy()
                ydl_opts.update({
                    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                    'merge_output_format': 'mp4',
                })

            else: # download_type == 'audio'
                # Options pour l'Audio (meilleure qualité MP3)
                ydl_opts = common_opts.copy()
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '0', # 0 = VBR Max Qualité (meilleur)
                    }, {
                        'key': 'EmbedThumbnail', # Intègre la miniature
                    }],
                })

            # Lancement du téléchargement
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.journal("Démarrage du processus...")
                ydl.download([url])
            
            self.journal("\nSUCCÈS : Tous les téléchargements sont terminés !")

        except Exception as e:
            self.journal(f"\nERREUR : {e}")
        finally:
            # Réactiver le bouton, quoi qu'il arrive
            self.root.after(0, self.reactiver_bouton)

    def reactiver_bouton(self):
        """Réactive le bouton de téléchargement et réinitialise le statut."""
        self.btn_telecharger.config(state='normal', text="Télécharger")
        self.update_progress(0, "Terminé. Prêt pour le prochain téléchargement.")
        if self.progress_bar['value'] > 0 and self.progress_bar['value'] < 100:
             self.update_progress(100, "Terminé.")


# --- Démarrage de l'application ---
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = DownloaderApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Erreur au lancement de l'application: {e}")
        print("Assurez-vous que l'environnement graphique est disponible.")
        sys.exit(1)