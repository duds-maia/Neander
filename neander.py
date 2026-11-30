"""
Simulador Neander em Python (interface Tkinter) - layout inspirado no WNeander.

Instruções do Neander:
  NOP 0   | STA 16  | LDA 32  | ADD 48 | OR 64 | AND 80
  NOT 96  | JMP 128 | JN 144  | JZ 160 | HLT 240
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# código -> (nome, usa endereço?)
INSTRUCOES = {
    0: ("NOP", False), 16: ("STA", True), 32: ("LDA", True), 48: ("ADD", True),
    64: ("OR", True), 80: ("AND", True), 96: ("NOT", False), 128: ("JMP", True),
    144: ("JN", True), 160: ("JZ", True), 240: ("HLT", False),
}
CODIGOS = {nome: cod for cod, (nome, _) in INSTRUCOES.items()}
DESCRICAO = {
    "NOP": "Nenhuma operação", "STA": "MEM[end] ← AC", "LDA": "AC ← MEM[end]",
    "ADD": "AC ← AC + MEM[end]", "OR": "AC ← AC OR MEM[end]", "AND": "AC ← AC AND MEM[end]",
    "NOT": "AC ← NOT AC", "JMP": "PC ← end", "JN": "se N=1: PC ← end",
    "JZ": "se Z=1: PC ← end", "HLT": "Termina a execução",
}

# Cores
COR_FUNDO = "#d9d9d9"
COR_PC = "#ffe08a"
COR_ALTERADO = "#b9e6b9"
COR_LED_ON = "#e23b3b"
COR_LED_OFF = "#7a7a7a"
COR_DISPLAY = "#0b2a0b"
COR_DISPLAY_TXT = "#4cff4c"


class Neander:
    def __init__(self):
        self.mem = [0] * 256
        self.reset()

    def reset(self):
        self.ac = 0
        self.pc = 0
        self.parado = False
        self.instrucoes = 0
        self.acessos = 0
        self.ultimo_escrito = None

    @property
    def n(self):  # negativo (bit 7 ligado)
        return 1 if self.ac >= 128 else 0

    @property
    def z(self):  # zero
        return 1 if self.ac == 0 else 0

    def passo(self):
        """Executa uma instrução. Retorna False se encontrou HLT."""
        cod = self.mem[self.pc] & 0xF0   # só os 4 bits de cima importam
        end = self.mem[(self.pc + 1) % 256]
        nome, usa_end = INSTRUCOES.get(cod, ("NOP", False))
        self.acessos += 1
        if nome == "HLT":
            self.parado = True
            return False
        self.pc = (self.pc + (2 if usa_end else 1)) % 256
        self.instrucoes += 1
        self.ultimo_escrito = None
        if usa_end:
            self.acessos += 1

        if nome == "STA":
            self.mem[end] = self.ac
            self.ultimo_escrito = end
            self.acessos += 1
        elif nome == "LDA": self.ac = self.mem[end]; self.acessos += 1
        elif nome == "ADD": self.ac = (self.ac + self.mem[end]) % 256; self.acessos += 1
        elif nome == "OR":  self.ac = self.ac | self.mem[end]; self.acessos += 1
        elif nome == "AND": self.ac = self.ac & self.mem[end]; self.acessos += 1
        elif nome == "NOT": self.ac = (~self.ac) & 0xFF
        elif nome == "JMP": self.pc = end
        elif nome == "JN" and self.n: self.pc = end
        elif nome == "JZ" and self.z: self.pc = end
        return True

    # Formato .mem do WNeander: cabeçalho 03 4E 44 52 + 256 posições de 2 bytes
    def salvar(self, caminho):
        dados = bytearray([0x03, 0x4E, 0x44, 0x52])
        for v in self.mem:
            dados += bytes([v, 0])
        with open(caminho, "wb") as f:
            f.write(dados)

    def abrir(self, caminho):
        with open(caminho, "rb") as f:
            dados = f.read()
        dados = dados[4:]  # pula o cabeçalho
        for i in range(256):
            self.mem[i] = dados[i * 2] if i * 2 < len(dados) else 0


def com_sinal(v):
    """Mostra o valor em complemento de 2 (ex.: 255 -> -1)."""
    return v - 256 if v >= 128 else v


class App:
    def __init__(self, raiz):
        self.cpu = Neander()
        self.raiz = raiz
        self.rodando = False
        self.hexa = tk.BooleanVar(value=False)
        self.velocidade = tk.IntVar(value=5)
        self.editor = None
        raiz.title("Simulador Neander")
        raiz.configure(bg=COR_FUNDO)
        raiz.minsize(900, 600)

        self.estilo()
        self.criar_menu()
        self.criar_barra_ferramentas()

        corpo = tk.Frame(raiz, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=6, pady=4)
        self.criar_painel_esquerdo(corpo)
        self.criar_tabelas(corpo)
        self.criar_barra_status()
        self.atalhos()
        self.atualizar()

    # ------------------------------------------------------------------ visual
    def estilo(self):
        s = ttk.Style()
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("Treeview", rowheight=21, font=("Consolas", 10))
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        s.configure("Tool.TButton", padding=(8, 4), font=("Segoe UI", 9))

    def criar_menu(self):
        barra = tk.Menu(self.raiz)
        m = tk.Menu(barra, tearoff=0)
        m.add_command(label="Novo (limpar memória)", accelerator="Ctrl+N", command=self.limpar)
        m.add_command(label="Abrir...", accelerator="Ctrl+O", command=self.abrir)
        m.add_command(label="Salvar como...", accelerator="Ctrl+S", command=self.salvar)
        m.add_separator()
        m.add_command(label="Sair", command=self.raiz.destroy)
        barra.add_cascade(label="Arquivo", menu=m)

        m = tk.Menu(barra, tearoff=0)
        m.add_command(label="Executar", accelerator="F5", command=self.executar)
        m.add_command(label="Passo a passo", accelerator="F8", command=self.passo)
        m.add_command(label="Parar", accelerator="F6", command=self.parar)
        m.add_separator()
        m.add_command(label="Reiniciar (PC e AC = 0)", accelerator="F9", command=self.zerar)
        barra.add_cascade(label="Simulador", menu=m)

        m = tk.Menu(barra, tearoff=0)
        m.add_radiobutton(label="Decimal", variable=self.hexa, value=False, command=self.atualizar)
        m.add_radiobutton(label="Hexadecimal", variable=self.hexa, value=True, command=self.atualizar)
        barra.add_cascade(label="Exibir", menu=m)

        m = tk.Menu(barra, tearoff=0)
        m.add_command(label="Como usar", command=self.ajuda)
        m.add_command(label="Sobre", command=lambda: messagebox.showinfo(
            "Sobre", "Simulador Neander\nInspirado no WNeander (UFRGS)."))
        barra.add_cascade(label="Ajuda", menu=m)
        self.raiz.config(menu=barra)

    def criar_barra_ferramentas(self):
        barra = tk.Frame(self.raiz, bg=COR_FUNDO, bd=1, relief="raised")
        barra.pack(fill="x")
        itens = [
            ("📂 Abrir", self.abrir), ("💾 Salvar", self.salvar), None,
            ("▶ Executar", self.executar), ("⏭ Passo", self.passo),
            ("⏹ Parar", self.parar), ("↺ Reiniciar", self.zerar), None,
            ("🗑 Limpar memória", self.limpar),
        ]
        for it in itens:
            if it is None:
                ttk.Separator(barra, orient="vertical").pack(side="left", fill="y", padx=4, pady=2)
            else:
                ttk.Button(barra, text=it[0], command=it[1], style="Tool.TButton").pack(
                    side="left", padx=2, pady=3)
        # velocidade
        tk.Label(barra, text="Velocidade:", bg=COR_FUNDO).pack(side="left", padx=(16, 2))
        ttk.Scale(barra, from_=1, to=10, variable=self.velocidade, length=110).pack(side="left")
        tk.Label(barra, text="(lenta → rápida)", bg=COR_FUNDO, fg="gray").pack(side="left", padx=4)
        # decimal / hexa
        ttk.Radiobutton(barra, text="Hex", variable=self.hexa, value=True,
                        command=self.atualizar).pack(side="right", padx=6)
        ttk.Radiobutton(barra, text="Dec", variable=self.hexa, value=False,
                        command=self.atualizar).pack(side="right")

    def criar_painel_esquerdo(self, pai):
        esq = tk.Frame(pai, bg=COR_FUNDO)
        esq.pack(side="left", fill="y", padx=(0, 6))

        # Registradores
        reg = tk.LabelFrame(esq, text=" Registradores ", bg=COR_FUNDO, padx=8, pady=6,
                            font=("Segoe UI", 9, "bold"))
        reg.pack(fill="x")
        self.disp = {}
        for nome in ("AC", "PC"):
            quadro = tk.Frame(reg, bg=COR_FUNDO)
            quadro.pack(fill="x", pady=4)
            tk.Label(quadro, text=nome, bg=COR_FUNDO, font=("Segoe UI", 12, "bold"),
                     width=3).pack(side="left")
            col = tk.Frame(quadro, bg=COR_FUNDO)
            col.pack(side="left")
            d = tk.Label(col, text="0", width=14, bg=COR_DISPLAY, fg=COR_DISPLAY_TXT,
                         font=("Consolas", 15, "bold"), anchor="e", padx=6, relief="sunken", bd=2)
            d.pack()
            b = tk.Label(col, text="00000000", bg=COR_FUNDO, fg="#333", font=("Consolas", 10))
            b.pack(anchor="e")
            self.disp[nome] = (d, b)

        # Flags
        fl = tk.Frame(reg, bg=COR_FUNDO)
        fl.pack(fill="x", pady=(6, 0))
        self.leds = {}
        for nome, dica in (("N", "negativo"), ("Z", "zero")):
            q = tk.Frame(fl, bg=COR_FUNDO)
            q.pack(side="left", expand=True)
            c = tk.Canvas(q, width=22, height=22, bg=COR_FUNDO, highlightthickness=0)
            oval = c.create_oval(3, 3, 19, 19, fill=COR_LED_OFF, outline="#333", width=2)
            c.pack()
            tk.Label(q, text=f"{nome} ({dica})", bg=COR_FUNDO, font=("Segoe UI", 8)).pack()
            self.leds[nome] = (c, oval)

        # Estatísticas
        est = tk.LabelFrame(esq, text=" Execução ", bg=COR_FUNDO, padx=8, pady=6,
                            font=("Segoe UI", 9, "bold"))
        est.pack(fill="x", pady=6)
        self.lbl_inst = tk.Label(est, bg=COR_FUNDO, anchor="w", font=("Segoe UI", 9))
        self.lbl_inst.pack(fill="x")
        self.lbl_acessos = tk.Label(est, bg=COR_FUNDO, anchor="w", font=("Segoe UI", 9))
        self.lbl_acessos.pack(fill="x")
        self.lbl_prox = tk.Label(est, bg=COR_FUNDO, anchor="w", font=("Consolas", 10, "bold"))
        self.lbl_prox.pack(fill="x", pady=(4, 0))
        self.lbl_desc = tk.Label(est, bg=COR_FUNDO, anchor="w", fg="#444", font=("Segoe UI", 8))
        self.lbl_desc.pack(fill="x")

        # Conjunto de instruções
        ins = tk.LabelFrame(esq, text=" Instruções ", bg=COR_FUNDO, padx=6, pady=4,
                            font=("Segoe UI", 9, "bold"))
        ins.pack(fill="x")
        for cod, (nome, usa) in INSTRUCOES.items():
            lin = tk.Frame(ins, bg=COR_FUNDO)
            lin.pack(fill="x")
            tk.Label(lin, text=f"{nome}{' end' if usa else ''}", width=8, anchor="w",
                     bg=COR_FUNDO, font=("Consolas", 9, "bold")).pack(side="left")
            tk.Label(lin, text=f"{cod:3}", width=4, bg=COR_FUNDO, font=("Consolas", 9)).pack(side="left")
            tk.Label(lin, text=DESCRICAO[nome], anchor="w", bg=COR_FUNDO, fg="#444",
                     font=("Segoe UI", 8)).pack(side="left")

    def criar_tabelas(self, pai):
        centro = tk.Frame(pai, bg=COR_FUNDO)
        centro.pack(side="left", fill="both", expand=True)

        self.tab_prog = self.nova_tabela(
            centro, " Programa ", [("end", "End.", 55), ("val", "Valor", 65), ("inst", "Instrução", 130)])
        self.tab_dados = self.nova_tabela(
            centro, " Dados ", [("end", "End.", 55), ("val", "Valor", 65), ("sinal", "Com sinal", 75)])
        for t in (self.tab_prog, self.tab_dados):
            t.tag_configure("pc", background=COR_PC)
            t.tag_configure("alt", background=COR_ALTERADO)
            t.tag_configure("par", background="#f4f4f4")
            t.bind("<Double-1>", lambda e, t=t: self.editar(t, e))
            t.bind("<Return>", lambda e, t=t: self.editar_selecionado(t))
            t.bind("<F2>", lambda e, t=t: self.editar_selecionado(t))
        for i in range(256):
            self.tab_prog.insert("", "end", iid=str(i))
            self.tab_dados.insert("", "end", iid=str(i))

    def nova_tabela(self, pai, titulo, colunas):
        q = tk.LabelFrame(pai, text=titulo, bg=COR_FUNDO, font=("Segoe UI", 9, "bold"))
        q.pack(side="left", fill="both", expand=True, padx=3)
        tree = ttk.Treeview(q, columns=[c[0] for c in colunas], show="headings", height=22,
                            selectmode="browse")
        for col, tit, larg in colunas:
            tree.heading(col, text=tit)
            tree.column(col, width=larg, anchor="center")
        barra = ttk.Scrollbar(q, command=tree.yview)
        tree.configure(yscrollcommand=barra.set)
        tree.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return tree

    def criar_barra_status(self):
        self.status = tk.Label(self.raiz, text="", anchor="w", bg=COR_FUNDO, bd=1,
                               relief="sunken", font=("Segoe UI", 9), padx=6)
        self.status.pack(fill="x", side="bottom")
        self.msg("Pronto. Dê duplo clique em uma linha para editar (número ou instrução, ex.: LDA 128).")

    def atalhos(self):
        r = self.raiz
        r.bind("<F5>", lambda e: self.executar())
        r.bind("<F6>", lambda e: self.parar())
        r.bind("<F8>", lambda e: self.passo())
        r.bind("<F9>", lambda e: self.zerar())
        r.bind("<Control-o>", lambda e: self.abrir())
        r.bind("<Control-s>", lambda e: self.salvar())
        r.bind("<Control-n>", lambda e: self.limpar())

    def msg(self, texto):
        self.status.config(text=texto)

    # ----------------------------------------------------------------- formatos
    def fmt(self, v):
        return f"{v:02X}h" if self.hexa.get() else str(v)

    def parse_num(self, txt):
        t = txt.strip().lower()
        if t.startswith("0x"):
            return int(t, 16)
        if t.endswith("h"):
            return int(t[:-1], 16)
        return int(t, 16 if self.hexa.get() else 10)

    # ---------------------------------------------------------------- atualizar
    def mnemonicos(self):
        """Traduz o programa (a partir do 0, até o HLT) em texto."""
        mem = self.cpu.mem
        textos = [""] * 256
        i = 0
        while i < 256:
            nome, usa_end = INSTRUCOES.get(mem[i] & 0xF0, ("NOP", False))
            if nome == "NOP" and mem[i] == 0:
                i += 1
                continue
            if usa_end and i < 255:
                textos[i] = f"{nome} {self.fmt(mem[i + 1])}"
                textos[i + 1] = "   ↳ operando"
            else:
                textos[i] = nome
            i += 2 if usa_end else 1
            if nome == "HLT":
                break
        return textos

    def atualizar(self):
        c = self.cpu
        for nome, valor in (("AC", c.ac), ("PC", c.pc)):
            d, b = self.disp[nome]
            txt = self.fmt(valor)
            if nome == "AC":
                txt += f"  ({com_sinal(valor)})"
            d.config(text=txt)
            b.config(text=f"{valor:08b}")
        for nome, v in (("N", c.n), ("Z", c.z)):
            cv, ov = self.leds[nome]
            cv.itemconfig(ov, fill=COR_LED_ON if v else COR_LED_OFF)

        self.lbl_inst.config(text=f"Instruções executadas: {c.instrucoes}")
        self.lbl_acessos.config(text=f"Acessos à memória: {c.acessos}")
        cod = c.mem[c.pc] & 0xF0
        nome, usa = INSTRUCOES.get(cod, ("NOP", False))
        if c.parado:
            self.lbl_prox.config(text="Parado (HLT)", fg="#b00000")
            self.lbl_desc.config(text="Use Reiniciar para executar de novo")
        else:
            op = f" {self.fmt(c.mem[(c.pc + 1) % 256])}" if usa else ""
            self.lbl_prox.config(text=f"Próxima: {nome}{op}", fg="#000")
            self.lbl_desc.config(text=DESCRICAO[nome])

        textos = self.mnemonicos()
        for i in range(256):
            v = c.mem[i]
            tag = ("pc",) if i == c.pc else (("alt",) if i == c.ultimo_escrito else ())
            if not tag and i % 2:
                tag = ("par",)
            self.tab_prog.item(str(i), values=(self.fmt(i), self.fmt(v), textos[i]), tags=tag)
            tag_d = ("alt",) if i == c.ultimo_escrito else (("par",) if i % 2 else ())
            self.tab_dados.item(str(i), values=(self.fmt(i), self.fmt(v), com_sinal(v)), tags=tag_d)
        if not self.rodando:
            self.tab_prog.see(str(c.pc))
        if c.ultimo_escrito is not None:
            self.tab_dados.see(str(c.ultimo_escrito))

    # ------------------------------------------------------------------ edição
    def editar_selecionado(self, tree):
        sel = tree.selection()
        if sel:
            self.abrir_editor(tree, sel[0])

    def editar(self, tree, evento):
        linha = tree.identify_row(evento.y)
        if linha:
            self.abrir_editor(tree, linha)

    def abrir_editor(self, tree, iid):
        self.fechar_editor()
        tree.see(iid)
        tree.update_idletasks()
        x, y, w, h = tree.bbox(iid, "val") if tree is self.tab_dados else tree.bbox(iid, "inst")
        end = int(iid)
        if tree is self.tab_dados:
            inicial = self.fmt(self.cpu.mem[end])
        else:
            inicial = self.mnemonicos()[end]
            if inicial.startswith(" "):  # linha de operando
                inicial = self.fmt(self.cpu.mem[end])
        ent = tk.Entry(tree, font=("Consolas", 10), justify="center")
        ent.place(x=x, y=y, width=w, height=h)
        ent.insert(0, inicial)
        ent.select_range(0, "end")
        ent.focus_set()
        self.editor = ent
        ent.bind("<Return>", lambda e: self.confirmar(tree, end, ent))
        ent.bind("<Escape>", lambda e: self.fechar_editor())
        ent.bind("<FocusOut>", lambda e: self.fechar_editor())

    def fechar_editor(self):
        if self.editor is not None:
            ed, self.editor = self.editor, None
            ed.destroy()

    def confirmar(self, tree, end, ent):
        texto = ent.get().strip().upper()
        try:
            partes = texto.split()
            if not partes:
                raise ValueError
            if partes[0] in CODIGOS:
                nome = partes[0]
                usa = INSTRUCOES[CODIGOS[nome]][1]
                self.cpu.mem[end] = CODIGOS[nome]
                if usa and len(partes) > 1:
                    arg = self.parse_num(partes[1])
                    if not 0 <= arg <= 255:
                        raise ValueError
                    self.cpu.mem[(end + 1) % 256] = arg
            else:
                val = self.parse_num(partes[0])
                if not -128 <= val <= 255:
                    raise ValueError
                self.cpu.mem[end] = val % 256
        except ValueError:
            messagebox.showerror("Valor inválido",
                                 "Digite um número (-128 a 255) ou uma instrução, "
                                 "ex.: LDA 128, ADD 129, HLT.")
            return
        self.fechar_editor()
        self.cpu.ultimo_escrito = None
        self.atualizar()
        prox = str((end + 1) % 256)
        tree.selection_set(prox)
        tree.focus(prox)
        tree.see(prox)
        tree.focus_set()
        self.msg(f"Posição {end} gravada.")

    # ---------------------------------------------------------------- execução
    def atraso(self):
        return int(1000 / (1.5 ** self.velocidade.get()) / 1.5) + 1

    def passo(self):
        self.fechar_editor()
        if not self.cpu.passo():
            self.msg("Programa terminou (HLT).")
        else:
            self.msg("Instrução executada.")
        self.atualizar()

    def executar(self):
        self.fechar_editor()
        if self.rodando:
            return
        self.rodando = True
        self.contador = 0
        self.msg("Executando...  (F6 para parar)")
        self.ciclo()

    def ciclo(self):
        if not self.rodando:
            return
        self.contador += 1
        if not self.cpu.passo():
            self.rodando = False
            self.atualizar()
            self.msg("Programa terminou (HLT).")
            return
        if self.contador >= 100000:
            self.rodando = False
            self.atualizar()
            messagebox.showwarning("Neander", "Parou após 100000 instruções (laço infinito?).")
            self.msg("Execução interrompida (possível laço infinito).")
            return
        if self.velocidade.get() >= 10:   # máxima: atualiza a tela só de vez em quando
            for _ in range(200):
                if not self.cpu.passo():
                    self.rodando = False
                    self.atualizar()
                    self.msg("Programa terminou (HLT).")
                    return
                self.contador += 1
            self.atualizar()
            self.raiz.after(1, self.ciclo)
        else:
            self.atualizar()
            self.raiz.after(self.atraso(), self.ciclo)

    def parar(self):
        if self.rodando:
            self.rodando = False
            self.atualizar()
            self.msg("Execução interrompida.")

    def zerar(self):
        self.rodando = False
        self.cpu.reset()
        self.atualizar()
        self.msg("PC e AC zerados.")

    def limpar(self):
        if messagebox.askyesno("Limpar memória", "Apagar todo o conteúdo da memória?"):
            self.rodando = False
            self.cpu.mem = [0] * 256
            self.cpu.reset()
            self.atualizar()
            self.msg("Memória limpa.")

    def abrir(self):
        caminho = filedialog.askopenfilename(filetypes=[("Memória Neander", "*.mem"),
                                                        ("Todos", "*.*")])
        if caminho:
            try:
                self.cpu.abrir(caminho)
            except OSError as e:
                messagebox.showerror("Erro", f"Não foi possível abrir:\n{e}")
                return
            self.cpu.reset()
            self.atualizar()
            self.msg(f"Aberto: {caminho}")

    def salvar(self):
        caminho = filedialog.asksaveasfilename(defaultextension=".mem",
                                               filetypes=[("Memória Neander", "*.mem")])
        if caminho:
            self.cpu.salvar(caminho)
            self.msg(f"Salvo: {caminho}")

    def ajuda(self):
        messagebox.showinfo("Como usar", (
            "• Duplo clique (ou Enter/F2) numa linha de Programa ou Dados para editar.\n"
            "• Na tabela Programa você pode digitar a instrução completa: LDA 128.\n"
            "• Ao confirmar, o cursor desce para a próxima posição.\n"
            "• Executar (F5), Passo (F8), Parar (F6), Reiniciar (F9).\n"
            "• Linha amarela = próxima instrução (PC); verde = última posição escrita.\n"
            "• Exibir/Hex-Dec alterna a base dos números."))


if __name__ == "__main__":
    raiz = tk.Tk()
    App(raiz)
    raiz.mainloop()
