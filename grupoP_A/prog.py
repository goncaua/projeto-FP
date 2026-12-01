from datetime import datetime
import os
import sys
import tkinter
from tkinter import filedialog, messagebox, scrolledtext, ttk

DESCONTO_IDA_E_VOLTA = 0.15


def carregar_voos(caminho_ficheiro):
    if not os.path.isfile(caminho_ficheiro):
        raise FileNotFoundError(f"Ficheiro não encontrado: '{caminho_ficheiro}'")

    with open(caminho_ficheiro, "r", encoding="utf-8") as f:
        linhas = f.readlines()

    if len(linhas) == 0:
        raise ValueError("O ficheiro de voos está vazio.")

    cabecalho = linhas[0].strip().split()
    esperado = ["codigo", "origem", "destino", "partida", "preco", "lugares"]
    if [c.lower() for c in cabecalho] != esperado:
        raise ValueError("Cabeçalho inválido no ficheiro de voos.")

    voos = []
    codigos_usados = []

    for i in range(1, len(linhas)):
        texto = linhas[i].strip()
        if texto == "":
            continue

        partes = texto.split()
        if len(partes) < 7:
            raise ValueError(f"Linha {i + 1} mal formatada: '{texto}'")

        codigo = partes[0].strip().upper()
        origem = partes[1].strip().upper()
        destino = partes[2].strip().upper()
        partida_str = f"{partes[3]} {partes[4]}"
        preco_str = partes[5].replace(",", ".")
        lugares_str = partes[6]

        preco = float(preco_str)
        lugares = int(lugares_str)
        if preco < 0 or lugares < 0:
            raise ValueError(f"Valores negativos na linha {i + 1}.")

        if codigo in codigos_usados:
            raise ValueError(f"Código de voo duplicado: {codigo}")

        partida_dt = datetime.strptime(partida_str, "%Y-%m-%d %H:%M")
        codigos_usados.append(codigo)
        voos.append([codigo, origem, destino, partida_str, partida_dt, preco, lugares])

    return voos


def guardar_voos(caminho_ficheiro, voos):
    with open(caminho_ficheiro, "w", encoding="utf-8") as f:
        f.write("codigo   origem  destino  partida           preco  lugares\n")
        for voo in voos:
            linha = (
                f"{voo[0]:<8} {voo[1]:<7} {voo[2]:<8} "
                f"{voo[3]:<17} {voo[5]:>6.2f} {voo[6]:>4d}\n"
            )
            f.write(linha)


def procurar_voo(voos, codigo):
    codigo_proc = codigo.strip().upper()
    for voo in voos:
        if voo[0] == codigo_proc:
            return voo
    return None


def obter_qtd_na_reserva(reserva, codigo):
    for item in reserva:
        if item[0] == codigo:
            return item[1]
    return 0


def adicionar_ou_somar_reserva(reserva, codigo, qtd):
    for item in reserva:
        if item[0] == codigo:
            item[1] = item[1] + qtd
            return
    reserva.append([codigo, qtd])


def calcular_linhas_reserva(voos, reserva):
    linhas = []
    for codigo, qtd in reserva:
        voo = procurar_voo(voos, codigo)
        if voo is not None and qtd > 0:
            preco_unit = voo[5]
            subtotal_base = preco_unit * qtd
            linhas.append([voo, qtd, subtotal_base, 0.0, subtotal_base, False])

    linhas.sort(key=lambda x: (x[0][4], x[0][0]))

    regressos_ja_descontados = []

    for i in range(len(linhas)):
        if i in regressos_ja_descontados:
            continue
        voo_ida = linhas[i][0]

        for j in range(len(linhas)):
            if j == i or j in regressos_ja_descontados:
                continue
            voo_volta = linhas[j][0]

            mesma_rota_inversa = (voo_volta[1] == voo_ida[2]) and (voo_volta[2] == voo_ida[1])
            depois_da_ida = voo_volta[4] > voo_ida[4]

            if mesma_rota_inversa and depois_da_ida:
                base_volta = linhas[j][2]
                desconto = base_volta * DESCONTO_IDA_E_VOLTA
                total_volta = base_volta - desconto

                linhas[j][3] = desconto
                linhas[j][4] = total_volta
                linhas[j][5] = True
                regressos_ja_descontados.append(j)
                break

    return linhas


def gerar_fatura(voos, reserva):
    linhas_calc = calcular_linhas_reserva(voos, reserva)

    total_base = 0.0
    total_descontos = 0.0
    total_final = 0.0

    for item in linhas_calc:
        total_base = total_base + item[2]
        total_descontos = total_descontos + item[3]
        total_final = total_final + item[4]

    texto = []
    texto.append("=" * 94)
    texto.append("FATURA DE RESERVA DE VOOS".center(94))
    texto.append(f"Emitida em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(94))
    texto.append("=" * 94)
    texto.append(
        f"{'Código':<8} | {'Origem':<6} | {'Destino':<7} | {'Partida':<16} | "
        f"{'Lug.':>4} | {'Base (€)':>8} | {'Desc. (€)':>9} | {'Total (€)':>9}"
    )
    texto.append("-" * 94)

    for item in linhas_calc:
        voo = item[0]
        texto.append(
            f"{voo[0]:<8} | {voo[1]:<6} | {voo[2]:<7} | {voo[3]:<16} | "
            f"{item[1]:>4d} | {item[2]:>8.2f} | {item[3]:>9.2f} | {item[4]:>9.2f}"
        )

    texto.append("-" * 94)
    texto.append(f"{'Subtotal Base:':>82} {total_base:>9.2f} €")
    texto.append(f"{'Total Descontos (15%):':>82} {-total_descontos:>9.2f} €")
    texto.append(f"{'TOTAL A PAGAR:':>82} {total_final:>9.2f} €")
    texto.append("=" * 94)

    return "\n".join(texto)


def main():
    ficheiro_voos = sys.argv[1] if len(sys.argv) > 1 else "voos.txt"

    root = tkinter.Tk()
    try:
        voos = carregar_voos(ficheiro_voos)
    except Exception as erro:
        messagebox.showerror("Erro ao carregar ficheiro", str(erro))
        root.destroy()
        sys.exit(1)

    reserva = []

    root.title(f"Reservas de Voos - {os.path.basename(ficheiro_voos)}")
    root.geometry("980x680")
    root.minsize(820, 560)

    barra_topo = ttk.Frame(root, padding=(12, 10))
    barra_topo.pack(fill=tkinter.X)

    ttk.Label(
        barra_topo,
        text=f"Ficheiro: {ficheiro_voos}",
        font=("TkDefaultFont", 10, "bold"),
    ).pack(side=tkinter.LEFT)

    notebook = ttk.Notebook(root, padding=(10, 0, 10, 10))
    notebook.pack(fill=tkinter.BOTH, expand=True)

    #Separador 1: Consultar Voos e Reservar
    aba_voos = ttk.Frame(notebook, padding=10)
    notebook.add(aba_voos, text="1. Consultar Voos e Reservar")

    painel_filtros = ttk.LabelFrame(aba_voos, text="Filtros", padding=10)
    painel_filtros.pack(fill=tkinter.X)

    var_origem = tkinter.StringVar()
    var_destino = tkinter.StringVar()
    var_data = tkinter.StringVar()
    var_preco_max = tkinter.StringVar()
    var_lugares_min = tkinter.StringVar()
    var_codigo = tkinter.StringVar()
    var_qtd = tkinter.StringVar(value="1")

    ttk.Label(painel_filtros, text="Origem:").grid(row=0, column=0, padx=(0, 4))
    ttk.Entry(painel_filtros, textvariable=var_origem, width=8).grid(row=0, column=1, padx=(0, 10))

    ttk.Label(painel_filtros, text="Destino:").grid(row=0, column=2, padx=(0, 4))
    ttk.Entry(painel_filtros, textvariable=var_destino, width=8).grid(row=0, column=3, padx=(0, 10))

    ttk.Label(painel_filtros, text="Data (AAAA-MM-DD):").grid(row=0, column=4, padx=(0, 4))
    ttk.Entry(painel_filtros, textvariable=var_data, width=12).grid(row=0, column=5, padx=(0, 10))

    ttk.Label(painel_filtros, text="Preço máx (€):").grid(row=0, column=6, padx=(0, 4))
    ttk.Entry(painel_filtros, textvariable=var_preco_max, width=9).grid(row=0, column=7, padx=(0, 10))

    ttk.Label(painel_filtros, text="Lugares mín.:").grid(row=0, column=8, padx=(0, 4))
    ttk.Entry(painel_filtros, textvariable=var_lugares_min, width=7).grid(row=0, column=9, padx=(0, 10))

    frame_tabela = ttk.Frame(aba_voos)
    frame_tabela.pack(fill=tkinter.BOTH, expand=True, pady=10)

    colunas = ("codigo", "origem", "destino", "partida", "preco", "lugares")
    tree_voos = ttk.Treeview(frame_tabela, columns=colunas, show="headings", height=12)

    tree_voos.heading("codigo", text="Código")
    tree_voos.heading("origem", text="Origem")
    tree_voos.heading("destino", text="Destino")
    tree_voos.heading("partida", text="Data e Hora de Partida")
    tree_voos.heading("preco", text="Preço (€)")
    tree_voos.heading("lugares", text="Lugares Disp.")

    tree_voos.column("codigo", width=90, anchor=tkinter.W)
    tree_voos.column("origem", width=90, anchor=tkinter.W)
    tree_voos.column("destino", width=90, anchor=tkinter.W)
    tree_voos.column("partida", width=180, anchor=tkinter.W)
    tree_voos.column("preco", width=110, anchor=tkinter.E)
    tree_voos.column("lugares", width=120, anchor=tkinter.E)

    scrollbar = ttk.Scrollbar(frame_tabela, orient=tkinter.VERTICAL, command=tree_voos.yview)
    tree_voos.configure(yscrollcommand=scrollbar.set)
    tree_voos.pack(side=tkinter.LEFT, fill=tkinter.BOTH, expand=True)
    scrollbar.pack(side=tkinter.RIGHT, fill=tkinter.Y)

    painel_reserva = ttk.LabelFrame(aba_voos, text="Adicionar Voo à Reserva", padding=10)
    painel_reserva.pack(fill=tkinter.X)

    ttk.Label(painel_reserva, text="Código do voo:").pack(side=tkinter.LEFT, padx=(0, 6))
    ttk.Entry(painel_reserva, textvariable=var_codigo, width=12).pack(side=tkinter.LEFT, padx=(0, 14))

    ttk.Label(painel_reserva, text="Número de lugares:").pack(side=tkinter.LEFT, padx=(0, 6))
    ttk.Entry(painel_reserva, textvariable=var_qtd, width=8).pack(side=tkinter.LEFT, padx=(0, 14))

    #Separador 2: Consultar Reserva
    aba_reserva = ttk.Frame(notebook, padding=10)
    notebook.add(aba_reserva, text="2. Consultar Reserva")

    txt_reserva = scrolledtext.ScrolledText(
        aba_reserva, height=18, font=("Courier New", 10), state=tkinter.DISABLED
    )
    txt_reserva.pack(fill=tkinter.BOTH, expand=True)

    barra_reserva = ttk.Frame(aba_reserva, padding=(0, 10, 0, 0))
    barra_reserva.pack(fill=tkinter.X)

    #Separador 3: Fatura
    aba_fatura = ttk.Frame(notebook, padding=10)
    notebook.add(aba_fatura, text="3. Fatura")

    txt_fatura = scrolledtext.ScrolledText(
        aba_fatura, height=20, font=("Courier New", 10), state=tkinter.DISABLED
    )
    txt_fatura.pack(fill=tkinter.BOTH, expand=True)

    barra_fatura = ttk.Frame(aba_fatura, padding=(0, 10, 0, 0))
    barra_fatura.pack(fill=tkinter.X)

    def mostrar_voos(lista_voos):
        for item in tree_voos.get_children():
            tree_voos.delete(item)
        for voo in lista_voos:
            tree_voos.insert(
                "",
                tkinter.END,
                values=(voo[0], voo[1], voo[2], voo[3], f"{voo[5]:.2f}", voo[6]),
            )

    def filtrar():
        origem = var_origem.get().strip().upper()
        destino = var_destino.get().strip().upper()
        data_texto = var_data.get().strip()
        preco_texto = var_preco_max.get().strip().replace(",", ".")
        lugares_texto = var_lugares_min.get().strip()

        data_filtro = None
        if data_texto != "":
            try:
                data_filtro = datetime.strptime(data_texto, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showwarning("Data inválida", "Use o formato AAAA-MM-DD.")
                return

        preco_max = None
        if preco_texto != "":
            try:
                preco_max = float(preco_texto)
                if preco_max < 0:
                    messagebox.showwarning("Preço inválido", "O preço máximo não pode ser negativo.")
                    return
            except ValueError:
                messagebox.showwarning("Preço inválido", "Indique um número válido para o preço.")
                return

        lugares_min = None
        if lugares_texto != "":
            try:
                lugares_min = int(lugares_texto)
                if lugares_min < 0:
                    messagebox.showwarning("Lugares inválidos", "O mínimo de lugares não pode ser negativo.")
                    return
            except ValueError:
                messagebox.showwarning("Lugares inválidos", "Indique um número inteiro válido.")
                return

        resultado = []
        for voo in voos:
            if origem != "" and voo[1] != origem:
                continue
            if destino != "" and voo[2] != destino:
                continue
            if data_filtro is not None and voo[4].date() != data_filtro:
                continue
            if preco_max is not None and voo[5] > preco_max:
                continue
            if lugares_min is not None and voo[6] < lugares_min:
                continue
            resultado.append(voo)

        mostrar_voos(resultado)

    def limpar_filtros():
        var_origem.set("")
        var_destino.set("")
        var_data.set("")
        var_preco_max.set("")
        var_lugares_min.set("")
        mostrar_voos(voos)

    def ao_clicar_tabela(_evento):
        selecionados = tree_voos.selection()
        if selecionados:
            valores = tree_voos.item(selecionados[0], "values")
            if valores:
                var_codigo.set(valores[0])

    def atualizar_reserva_texto():
        txt_reserva.configure(state=tkinter.NORMAL)
        txt_reserva.delete("1.0", tkinter.END)

        if len(reserva) == 0:
            txt_reserva.insert(tkinter.END, "A reserva está vazia.\n")
        else:
            linhas_calc = calcular_linhas_reserva(voos, reserva)
            total_geral = 0.0

            txt_reserva.insert(tkinter.END, "RESERVA ATUAL\n")
            txt_reserva.insert(tkinter.END, "-" * 80 + "\n")

            for item in linhas_calc:
                voo = item[0]
                qtd = item[1]
                total_item = item[4]
                tem_desc = item[5]
                total_geral = total_geral + total_item

                extra = "  [Desconto ida e volta 15%]" if tem_desc else ""
                txt_reserva.insert(
                    tkinter.END,
                    f"* {voo[0]:<7} | {voo[1]} -> {voo[2]} | "
                    f"Partida: {voo[3]} | Lugares: {qtd} | "
                    f"Total: {total_item:.2f} €{extra}\n",
                )

            txt_reserva.insert(tkinter.END, "-" * 80 + "\n")
            txt_reserva.insert(tkinter.END, f"Total a pagar: {total_geral:.2f} €\n")

        txt_reserva.configure(state=tkinter.DISABLED)

    def adicionar_reserva():
        codigo = var_codigo.get().strip().upper()
        voo = procurar_voo(voos, codigo)
        if voo is None:
            messagebox.showerror("Erro", f"Não existe nenhum voo com o código '{codigo}'.")
            return

        try:
            qtd = int(var_qtd.get().strip())
        except ValueError:
            messagebox.showerror("Erro", "Indique um número inteiro de lugares.")
            return

        if qtd <= 0:
            messagebox.showerror("Erro", "O número de lugares tem de ser maior que zero.")
            return

        ja_reservado = obter_qtd_na_reserva(reserva, voo[0])
        if ja_reservado + qtd > voo[6]:
            messagebox.showerror(
                "Sem lugares suficientes",
                f"Só existem {voo[6]} lugares disponíveis no voo {voo[0]}.",
            )
            return

        adicionar_ou_somar_reserva(reserva, voo[0], qtd)
        atualizar_reserva_texto()
        messagebox.showinfo("Sucesso", f"Adicionado(s) {qtd} lugar(es) no voo {voo[0]}.")

    def limpar_reserva():
        reserva.clear()
        atualizar_reserva_texto()

    def pagar_e_faturar():
        if len(reserva) == 0:
            messagebox.showinfo("Reserva vazia", "Não há voos na reserva para pagar.")
            return

        linhas_calc = calcular_linhas_reserva(voos, reserva)
        for item in linhas_calc:
            voo = item[0]
            qtd = item[1]
            if qtd > voo[6]:
                messagebox.showerror(
                    "Erro",
                    f"Lugares insuficientes no voo {voo[0]} (disponíveis: {voo[6]}).",
                )
                return

        texto_fatura = gerar_fatura(voos, reserva)
        txt_fatura.configure(state=tkinter.NORMAL)
        txt_fatura.delete("1.0", tkinter.END)
        txt_fatura.insert(tkinter.END, texto_fatura + "\n")
        txt_fatura.configure(state=tkinter.DISABLED)

        for item in linhas_calc:
            voo = item[0]
            qtd = item[1]
            voo[6] = voo[6] - qtd

        reserva.clear()
        mostrar_voos(voos)
        atualizar_reserva_texto()
        messagebox.showinfo("Pagamento feito", "Fatura emitida no separador '3. Fatura'.")

    def guardar_fatura():
        conteudo = txt_fatura.get("1.0", tkinter.END).strip()
        if conteudo == "":
            messagebox.showinfo("Sem fatura", "Ainda não existe nenhuma fatura emitida.")
            return

        caminho = filedialog.asksaveasfilename(
            title="Guardar fatura",
            defaultextension=".txt",
            filetypes=[("Ficheiros de texto", "*.txt")],
        )
        if caminho:
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(conteudo + "\n")
            messagebox.showinfo("Guardado", "Fatura guardada com sucesso.")

    def terminar_e_guardar():
        resposta = messagebox.askyesnocancel(
            "Terminar e guardar",
            f"Deseja guardar as alterações no ficheiro original ({ficheiro_voos})?",
        )
        if resposta is None:
            return

        destino = ficheiro_voos
        if resposta is False:
            novo_caminho = filedialog.asksaveasfilename(
                title="Guardar ficheiro de voos",
                initialfile=os.path.basename(ficheiro_voos),
                defaultextension=".txt",
                filetypes=[("Ficheiros de texto", "*.txt")],
            )
            if not novo_caminho:
                return
            destino = novo_caminho

        guardar_voos(destino, voos)
        messagebox.showinfo("Guardado", f"Ficheiro guardado em '{destino}'.")
        root.destroy()

    ttk.Button(painel_filtros, text="Filtrar", command=filtrar).grid(row=0, column=10, padx=(0, 6))
    ttk.Button(painel_filtros, text="Limpar", command=limpar_filtros).grid(row=0, column=11)
    ttk.Button(painel_reserva, text="Adicionar à Reserva", command=adicionar_reserva).pack(side=tkinter.LEFT)

    ttk.Button(barra_reserva, text="Atualizar", command=atualizar_reserva_texto).pack(side=tkinter.LEFT)
    ttk.Button(barra_reserva, text="Limpar Reserva", command=limpar_reserva).pack(side=tkinter.LEFT, padx=8)
    ttk.Button(barra_reserva, text="Pagar e Emitir Fatura", command=pagar_e_faturar).pack(side=tkinter.RIGHT)

    ttk.Button(barra_topo, text="Pagar e Emitir Fatura", command=pagar_e_faturar).pack(side=tkinter.RIGHT, padx=(0, 8))
    ttk.Button(barra_topo, text="Terminar e Guardar", command=terminar_e_guardar).pack(side=tkinter.RIGHT)

    ttk.Button(barra_fatura, text="Guardar Fatura...", command=guardar_fatura).pack(side=tkinter.RIGHT)

    tree_voos.bind("<<TreeviewSelect>>", ao_clicar_tabela)
    root.protocol("WM_DELETE_WINDOW", terminar_e_guardar)

    mostrar_voos(voos)
    atualizar_reserva_texto()
    root.mainloop()


if __name__ == "__main__":
    main()