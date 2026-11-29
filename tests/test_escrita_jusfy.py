"""escrita-jusfy: tests of the slop/vocabulary checker (skills/escrita-jusfy/scripts/checar.py)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "escrita-jusfy", "scripts"))
import checar  # noqa: E402


def tipos(texto, **flags):
    checar.ESTRITO = flags.get("estrito", False)
    checar.EXTERNO = flags.get("externo", False)
    checar.BLOCOS = flags.get("blocos", False)
    checar.ANO = flags.get("ano", 2026)
    checar.carregar_ngramas()
    return [(a["tipo"], a["trecho"].lower()) for a in checar.checar(texto)]


class TestChecar(unittest.TestCase):
    def test_texto_limpo(self):
        self.assertEqual(tipos("O boleto do plano Black venceu ontem para 3 contas. @pagamentos, olham hoje?"), [])

    def test_muletas_e_calques(self):
        t = tipos("Vamos garantir uma solução robusta e endereçar o problema.")
        self.assertIn(("muleta", "garantir"), t)
        self.assertIn(("muleta", "robusta"), t)
        self.assertIn(("calque", "endereçar"), t)

    def test_aspas_e_codigo_sao_ignorados(self):
        self.assertEqual(tipos('Troque "robusto" e `garantir` pelo efeito. @time, ok?'), [])
        self.assertTrue(tipos('Troque "robusto" pelo efeito.', estrito=True))

    def test_vocabulario_do_time(self):
        t = tipos("Liberamos em ondas no HML.")
        self.assertIn(("vocabulário", "ondas"), t)
        self.assertIn(("vocabulário", "hml"), t)

    def test_data_e_dia_da_semana(self):
        t = tipos("All Hands na sexta, 05/12, 16h.", ano=2026)
        self.assertTrue(any(x[0] == "data" for x in t))
        self.assertFalse(any(x[0] == "data" for x in tipos("Reunião na sexta, 04/12.", ano=2026)))

    def test_externo_aponta_jargao(self):
        t = tipos("Olá, Ana,\nA captura falhou e abrimos um chamado.", externo=True)
        self.assertIn(("jargão interno", "captura"), t)
        self.assertIn(("jargão interno", "chamado"), t)

    def test_pedido_sem_destinatario(self):
        t = tipos("O deploy quebrou o login.\nConseguem olhar hoje?", blocos=True)
        self.assertTrue(any(x[0] == "pedido" for x in t))

    def test_sem_pedido_nao_acusa(self):
        self.assertFalse(any(x[0] == "pedido" for x in tipos("[Incidente] Login fora do ar das 14h02 às 14h31. Resolvido.\nPor que caiu? A memória do Redis encheu.", blocos=True)))
        self.assertFalse(any(x[0] == "pedido" for x in tipos("Dr(a). Ana, se não aparecer até segunda, me responda aqui, combinado?", blocos=True)))

    def test_pedido_novas_formas(self):
        for t in ("Novo GDC: dá pra colocar um atalho de Prazos?", "O escritório começa segunda. Você assume?",
                  "Os TLs repassem pros squads até segunda?", "Comercial, preenchem o endereço até quarta?"):
            self.assertTrue(any(x[0] == "pedido" for x in tipos(t, blocos=True)), t)
        self.assertFalse(any(x[0] == "pedido" for x in tipos("Quem assume? Ninguém tem tempo também?", blocos=True)))

    def test_topico_nao_e_destinatario(self):
        self.assertTrue(any(x[0] == "pedido" for x in tipos("[Pipeline] Conseguem olhar hoje?", blocos=True)))
        self.assertFalse(any(x[0] == "pedido" for x in tipos("[Pipeline] @ana, consegue olhar hoje?", blocos=True)))

    def test_dono_em_branco(self):
        t = tipos("Login voltou.\nPostmortem na terça (01/12), com @<?>.", blocos=True)
        self.assertTrue(any(x[0] == "lacuna" for x in t))
        self.assertTrue(any(x[0] == "lacuna" for x in tipos("Regra nova.\nVale a partir de <?>.", blocos=True)))

    def test_rascunho_com_4_lacunas(self):
        t = tipos("Repasse do deal.\nContato: <?>. Deal: <?>.\nAdmins em <?>. Export em <?>.", blocos=True)
        self.assertIn(("lacuna", "4 lacunas <?>"), t)
        self.assertNotIn(("lacuna", "3 lacunas <?>"), tipos("Repasse.\nContato: <?>. Deal: <?>. Export: <?>.", blocos=True))

    def test_termos_novos(self):
        t = tipos("Traga uma tarefa. A ideia é sair com ela pronta.\nGostaria de compartilhar o plano.\n"
                  "Contamos com a colaboração de todos.\nEspero que estejam todos bem.\nO ponto crítico é o prazo.\n"
                  "Dúvida: aqui na thread.")
        for trecho in ("a ideia é", "gostaria de compartilhar", "contamos com a colaboração", "espero que estejam todos bem",
                       "o ponto crítico é", "dúvida: aqui na thread"):
            self.assertTrue(any(x[1] == trecho for x in t), trecho)
        self.assertFalse(tipos("Link do postmortem aqui na thread quando sair."))

    def test_fecho_repetido(self):
        msgs = "\n---\n".join(f"Mudança {i} no fluxo hoje.\nDúvida, chamem aqui na thread." for i in range(3))
        self.assertTrue(any(x[0] == "fecho repetido" for x in tipos(msgs, blocos=True)))
        dois = "\n---\n".join(f"Mudança {i} no fluxo hoje.\nLink aqui na thread." for i in range(2))
        self.assertFalse(any(x[0] == "fecho repetido" for x in tipos(dois, blocos=True)))

    def test_copia_com_palavra_trocada(self):
        tipos("")
        checar.FONTES.append(checar.radicais("Mande pelo formulário do Jurídico `<link>` antes de enviar para fora."))
        t = [(a["tipo"]) for a in checar.checar("Como pedir: mande o DPA pelo formulário do Jurídico antes de enviar o contrato.")]
        self.assertIn("modelo copiado", t)

    def test_feriado_e_virada_de_ano(self):
        self.assertTrue(any("feriado" in a["sugestao"] for a in (checar.checar("Entrega na sexta, 25/12/2026."))))
        checar.ANO = None
        hoje = checar.datetime.date.today()
        antiga = hoje - checar.datetime.timedelta(days=90)
        if antiga.year == hoje.year:  # 90 dias atrás no mesmo ano: a data sem ano é do ano que vem
            self.assertEqual(checar.ano_da_data(antiga.day, antiga.month), hoje.year + 1)
        self.assertEqual(checar.ano_da_data(hoje.day, hoje.month), hoje.year)

    def test_trecho_desligado(self):
        self.assertEqual(tipos("<!-- checar: off -->\nrobusto, garantir\n<!-- checar: on -->\nTudo certo. @time"), [])


if __name__ == "__main__":
    unittest.main()
