"""Marca os pontos de calibração sobre a planta da SUA casa (um ou vários andares).

Uso (na pasta backend):
    pip install Pillow
    python gerador_de_coordenadas.py

1. "+ Andar": escolha a imagem da planta (PNG/JPG) e dê um nome ao andar.
   A imagem é copiada para docs/planta/.
2. Digite o nome do ponto EXATAMENTE como vai digitar na calibração do ESP32
   (minúsculas, sem acento), aperte Enter e clique no lugar dele na planta.
3. "Salvar" grava docs/planta/pontos.json, que o motor e o dashboard leem.

Clicar com o botão direito num ponto da lista remove o ponto.
Se já existir um pontos.json, ele é carregado para você continuar.
"""
import json
import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

try:
    from PIL import Image, ImageTk
except ImportError:
    raise SystemExit("Instale o Pillow antes:  pip install Pillow")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_PLANTA = os.path.join(RAIZ, "docs", "planta")
ARQUIVO = os.path.join(PASTA_PLANTA, "pontos.json")
LARGURA_MAX, ALTURA_MAX = 900, 680


class Marcador:
    def __init__(self, root):
        self.root = root
        root.title("Pontos de calibração na planta")
        self.dados = {"andares": [], "pontos": {}}
        self.andar = None          # id do andar exibido
        self.pendente = None       # ponto esperando o clique
        self.img_tk = None
        self.escala = 1.0
        self._montar_tela()
        self._carregar()

    # ── Interface ────────────────────────────────────────────────────────
    def _montar_tela(self):
        topo = tk.Frame(self.root, padx=8, pady=8)
        topo.pack(fill=tk.X)
        tk.Button(topo, text="+ Andar", command=self.novo_andar).pack(side=tk.LEFT)
        self.lista_andares = tk.Frame(topo)
        self.lista_andares.pack(side=tk.LEFT, padx=10)
        tk.Button(topo, text="Salvar", command=self.salvar, bg="#2ecc71").pack(side=tk.RIGHT)

        corpo = tk.Frame(self.root)
        corpo.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(corpo, width=LARGURA_MAX, height=ALTURA_MAX, bg="#ddd", cursor="crosshair")
        self.canvas.pack(side=tk.LEFT, padx=8, pady=8)
        self.canvas.bind("<Button-1>", self.clique)

        lado = tk.Frame(corpo, padx=8)
        lado.pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(lado, text="Nome do ponto (igual à calibração):").pack(anchor="w")
        self.entrada = tk.Entry(lado, width=28)
        self.entrada.pack(anchor="w")
        self.entrada.bind("<Return>", lambda e: self.preparar_ponto())
        tk.Button(lado, text="Marcar na planta", command=self.preparar_ponto).pack(anchor="w", pady=4)
        self.aviso = tk.Label(lado, text="Adicione um andar para começar.", fg="#c0392b", wraplength=220, justify="left")
        self.aviso.pack(anchor="w", pady=6)
        tk.Label(lado, text="Pontos deste andar (botão direito remove):").pack(anchor="w")
        self.lista = tk.Listbox(lado, width=30, height=24)
        self.lista.pack(anchor="w", fill=tk.Y, expand=True)
        self.lista.bind("<Button-3>", self.remover)

    def _carregar(self):
        if os.path.exists(ARQUIVO):
            with open(ARQUIVO, encoding="utf-8") as f:
                d = json.load(f)
            # Só aproveita andares com imagem própria (as plantas SVG de exemplo são ignoradas).
            proprios = {a["id"] for a in d.get("andares", []) if a.get("imagem")}
            self.dados["andares"] = [a for a in d.get("andares", []) if a["id"] in proprios]
            self.dados["pontos"] = {k: v for k, v in d.get("pontos", {}).items() if v.get("andar") in proprios}
        self._redesenhar_andares()
        if self.dados["andares"]:
            self.mostrar(self.dados["andares"][0]["id"])

    def _redesenhar_andares(self):
        for w in self.lista_andares.winfo_children():
            w.destroy()
        for a in self.dados["andares"]:
            rel = tk.RAISED if a["id"] != self.andar else tk.SUNKEN
            tk.Button(self.lista_andares, text=a["nome"], relief=rel,
                      command=lambda i=a["id"]: self.mostrar(i)).pack(side=tk.LEFT, padx=2)

    # ── Andares ──────────────────────────────────────────────────────────
    def novo_andar(self):
        caminho = filedialog.askopenfilename(title="Imagem da planta",
                                             filetypes=[("Imagens", "*.png *.jpg *.jpeg *.gif *.bmp")])
        if not caminho:
            return
        proximo = max([a["id"] for a in self.dados["andares"]], default=0) + 1
        nome = simpledialog.askstring("Nome do andar", "Nome do andar (ex.: Térreo, 2º andar):",
                                      initialvalue="Térreo" if proximo == 1 else f"{proximo}º andar")
        if not nome:
            return
        os.makedirs(PASTA_PLANTA, exist_ok=True)
        ext = os.path.splitext(caminho)[1].lower()
        destino = f"minha_planta_andar{proximo}{ext}"
        shutil.copyfile(caminho, os.path.join(PASTA_PLANTA, destino))
        self.dados["andares"].append({"id": proximo, "nome": nome, "imagem": "planta/" + destino})
        self.mostrar(proximo)

    def mostrar(self, andar_id):
        self.andar = andar_id
        a = next(x for x in self.dados["andares"] if x["id"] == andar_id)
        img = Image.open(os.path.join(RAIZ, "docs", a["imagem"]))
        self.escala = min(LARGURA_MAX / img.width, ALTURA_MAX / img.height, 1.0)
        self.w, self.h = int(img.width * self.escala), int(img.height * self.escala)
        self.img_tk = ImageTk.PhotoImage(img.resize((self.w, self.h)))
        self.canvas.config(width=self.w, height=self.h)
        self._redesenhar_andares()
        self._redesenhar_pontos()
        self.aviso.config(text="Digite o nome do ponto e aperte Enter.")

    # ── Pontos ───────────────────────────────────────────────────────────
    def preparar_ponto(self):
        nome = self.entrada.get().strip().lower()
        if not self.andar:
            messagebox.showinfo("Planta", "Adicione um andar primeiro.")
            return
        if nome:
            self.pendente = nome
            self.aviso.config(text=f"Clique na planta onde fica '{nome}'.")

    def clique(self, e):
        if not self.pendente:
            return
        x, y = round(100 * e.x / self.w, 1), round(100 * e.y / self.h, 1)
        self.dados["pontos"][self.pendente] = {"x": x, "y": y, "andar": self.andar,
                                               "rotulo": self.pendente.capitalize(), "comodo": self.pendente}
        self.pendente = None
        self.entrada.delete(0, tk.END)
        self.aviso.config(text="Ponto marcado. Digite o próximo.")
        self._redesenhar_pontos()

    def remover(self, e):
        i = self.lista.nearest(e.y)
        nome = self.lista.get(i) if i >= 0 else None
        if nome and messagebox.askyesno("Remover", f"Remover '{nome}'?"):
            self.dados["pontos"].pop(nome, None)
            self._redesenhar_pontos()

    def _redesenhar_pontos(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.img_tk)
        self.lista.delete(0, tk.END)
        for nome, p in sorted(self.dados["pontos"].items()):
            if p["andar"] != self.andar:
                continue
            cx, cy = p["x"] * self.w / 100, p["y"] * self.h / 100
            self.canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill="#e74c3c", outline="white", width=2)
            self.canvas.create_text(cx + 10, cy, text=nome, anchor="w", font=("Arial", 10, "bold"))
            self.lista.insert(tk.END, nome)

    def salvar(self):
        if not self.dados["pontos"]:
            messagebox.showinfo("Salvar", "Nenhum ponto marcado ainda.")
            return
        os.makedirs(PASTA_PLANTA, exist_ok=True)
        with open(ARQUIVO, "w", encoding="utf-8") as f:
            json.dump(self.dados, f, indent=2, ensure_ascii=False)
        messagebox.showinfo("Salvo", f"{len(self.dados['pontos'])} ponto(s) em {len(self.dados['andares'])} "
                                     f"andar(es) salvos em\n{ARQUIVO}")


if __name__ == "__main__":
    raiz = tk.Tk()
    Marcador(raiz)
    raiz.mainloop()
