# Floresta Alentejana
# Feito por Sofia Lima 27, Rafael Matos 25 e Marcelo Antero 20
# Turma 12º 2

import random
import time
import os
import sys

from dataclasses import dataclass, field

# ===== TEXTO COM EFEITO DE DIGITAÇÃO =====
# Escreve o texto letra a letra, com pausas maiores na pontuação
def printBonito(text="", delay=0.04):
    for letra in str(text):
        print(letra, end="", flush=True)
        if letra in ".!?":
            time.sleep(delay * 3)   # Pausa maior no fim de frase
        elif letra == ",":
            time.sleep(delay * 2)   # Pausa breve nas vírgulas
        else:
            time.sleep(delay)
    print()

# Igual ao printBonito, mas no fim espera pela resposta do jogador
def inputBonito(prompt="", delay=0.04):
    for letra in str(prompt):
        print(letra, end="", flush=True)
        if letra in ".!?":
            time.sleep(delay * 5)
        elif letra == ",":
            time.sleep(delay * 3)
        else:
            time.sleep(delay)
    return input()

# ===== PERSONAGEM =====
# Atributos de um personagem
@dataclass
class Attributes:
    forca: int = 0
    destreza: int = 0
    carisma: int = 0
    cartao_escola: bool = field(default=False, repr=False)
    HP: int = 0

# Uma classe tem um nome e os atributos com que começa
@dataclass(frozen=True)
class Class:
    name: str
    base_attributes: Attributes

# Classes que o jogo tem (o Plebeu é o castigo por uma escolha inválida)
Gladiador = Class(
    name="Gladiador",
    base_attributes=Attributes(forca=7, carisma=4, destreza=3, cartao_escola=False, HP=20),
)

Gatuno = Class(
    name="Gatuno",
    base_attributes=Attributes(forca=3, carisma=5, destreza=7, cartao_escola=True, HP=20),
)

Goliardo = Class(
    name="Goliardo",
    base_attributes=Attributes(forca=3, carisma=7, destreza=5, cartao_escola=False, HP=20),
)

Plebeu = Class(
    name="Plebeu",
    base_attributes=Attributes(forca=1, carisma=1, destreza=1, cartao_escola=False, HP=15),
)

# Liga o que o jogador escreve à classe correspondente
player_classes = {
    "gladiador": Gladiador,
    "gatuno": Gatuno,
    "goliardo": Goliardo,
}

# O jogador: nome, classe, atributos atuais e sítio onde está
@dataclass
class Player:
    name: str
    player_class: Class
    attributes: Attributes = field(init=False)
    location: str = "floresta"
    encontrou_cogumelo: bool = False

    @property
    def HP(self) -> int:
        return self.attributes.HP

    @HP.setter
    def HP(self, value: int) -> None:
        self.attributes.HP = value

    def __post_init__(self) -> None:
        self.attributes = Attributes(
            forca=self.player_class.base_attributes.forca,
            destreza=self.player_class.base_attributes.destreza,
            carisma=self.player_class.base_attributes.carisma,
            cartao_escola=self.player_class.base_attributes.cartao_escola,
            HP=self.player_class.base_attributes.HP,
        )

    def change_class(self, new_class: Class) -> None:
        # Mantém o que o jogador ganhou ou perdeu: só troca os valores base da classe
        atual = self.attributes
        antiga = self.player_class.base_attributes
        nova = new_class.base_attributes

        self.player_class = new_class
        self.attributes = Attributes(
            forca=nova.forca + (atual.forca - antiga.forca),
            destreza=nova.destreza + (atual.destreza - antiga.destreza),
            carisma=nova.carisma + (atual.carisma - antiga.carisma),
            cartao_escola=atual.cartao_escola or nova.cartao_escola,
            HP=max(1, nova.HP + (atual.HP - antiga.HP)),  # Mudar de classe nunca mata
        )

    def _change_attribute(self, attribute: str, amount: int) -> None:
        if attribute not in {"forca", "destreza", "carisma", "HP", "hp"}:
            raise ValueError(f"Unknown attribute: {attribute}")

        attribute_name = "HP" if attribute == "hp" else attribute
        current_value = getattr(self.attributes, attribute_name)
        setattr(self.attributes, attribute_name, current_value + amount)

    def add_attribute(self, attribute: str, amount: int = 1) -> None:
        self._change_attribute(attribute, abs(amount))

    def subtract_attribute(self, attribute: str, amount: int = 1) -> None:
        self._change_attribute(attribute, -abs(amount))

    def change_attribute(self, attribute: str, value: bool) -> None:
        if attribute != "cartao_escola":
            raise ValueError(f"Unknown attribute: {attribute}")

        self.attributes.cartao_escola = value

# Devolve um texto com os atributos atuais do jogador
def mostrar_stats(player):
    return (
        "Os teus stats são: \n"
        f" Força ==== {player.attributes.forca},\n "
        f"Destreza ==== {player.attributes.destreza},\n "
        f"Carisma ==== {player.attributes.carisma}\n"
        f" HP ==== {player.attributes.HP}\n"
        + ("E tens o cartão da escola!" if player.attributes.cartao_escola else "")
    )

# Nomes dos atributos tal como aparecem ao jogador
nomes_stats = {"forca": "Força", "destreza": "Destreza", "carisma": "Carisma"}

# Tabela de eventos aleatórios do botão (só para o Plebeu).
# Lança-se um dado de 1 a 100; cada intervalo é a probabilidade (%) de um evento:
#   1-4    +1 Força                 5-8    +1 Destreza
#   9-12   +1 Carisma               13-17  +3 num stat ao acaso
#   18-27  -2 num stat ao acaso     28-35  morte (4 cavaleiros)
#   36-45  mudar de cenário         46-55  -1 Força
#   56-65  -1 Carisma               66-75  -1 Destreza
#   76-87  voltar ao início         88-93  ganhar o cartão da escola
#   94-96  mudar de classe          97-100 FIM MEH
def tplebeu(player):
    dado = random.randint(1, 100)
    if dado <= 4:
        player.add_attribute("forca", 1)
        printBonito("Ganhas +1 Força!")
    elif dado <= 8:
        player.add_attribute("destreza", 1)
        printBonito("Ganhas +1 Destreza!")
    elif dado <= 12:
        player.add_attribute("carisma", 1)
        printBonito("Ganhas +1 Carisma!")
    elif dado <= 17:
        atributo = random.choice(["forca", "destreza", "carisma"])
        player.add_attribute(atributo, 3)
        printBonito(f"Ganhas +3 {nomes_stats[atributo]}!")
    elif dado <= 27:
        atributo = random.choice(["forca", "destreza", "carisma"])
        player.subtract_attribute(atributo, 2)
        printBonito(f"Perdes 2 {nomes_stats[atributo]}!")
    elif dado <= 35:
        printBonito("Aparecem os 4 cavaleiros do apocalipse e morres!")
        restart()
    elif dado <= 45:
        if player.location == "ruínas":
            printBonito("De repente caíste num buraco para dentro de uma gruta!")
            cenario_gruta(player)
        elif player.location == "gruta":
            printBonito("Ficas assustado com a gruta e corres!\n\nQuando dás por ti, estás no meio da floresta num local muito escuro e com uma névoa muito densa...")
            cenario_sombras(player)
        elif player.location == "sombras":
            printBonito("A névoa começa a ficar cada vez mais densa e sentes-te perdido...\n\nQuando dás por ti, estás no meio das ruínas...")
            cenario_ruinas(player)
        else:
            printBonito("Oh!\nEstás no meio da floresta e não sabes para onde ir... Tens de escolher um caminho!")
            cenario_floresta(player)
    elif dado <= 55:
        player.subtract_attribute("forca", 1)
        printBonito("Perdes 1 Força!")
    elif dado <= 65:
        player.subtract_attribute("carisma", 1)
        printBonito("Perdes 1 Carisma!")
    elif dado <= 75:
        player.subtract_attribute("destreza", 1)
        printBonito("Perdes 1 Destreza!")
    elif dado <= 87:
        printBonito("Deixaste cair o teu porta-chaves favorito. Tens de voltar para o início...")
        cenario_floresta(player)
    elif dado <= 93:
        player.change_attribute("cartao_escola", True)
        printBonito("Ganhas o cartão da escola")
    elif dado <= 96:
        nova_classe = random.choice([Goliardo, Gatuno, Gladiador])
        player.change_class(nova_classe)
        printBonito(f"Tornas-te {nova_classe.name}!")
    else:
        fim_meh(player)

# Tabela de eventos aleatórios do botão (Gladiador, Gatuno e Goliardo).
# Lança-se um dado de 1 a 100; cada intervalo é a probabilidade (%) de um evento:
#   1-7    +1 Força                 8-14   +1 Destreza
#   15-21  +1 Carisma               22-28  +3 num stat ao acaso
#   29-34  -2 num stat ao acaso     35-40  morte (4 cavaleiros)
#   41-48  mudar de cenário         49-54  -1 Força
#   55-60  -1 Carisma               61-66  -1 Destreza
#   67-78  voltar ao início         79-90  ganhar o cartão da escola
#   91-92  mudar de classe          93-98  FIM MEH
#   99-100 tornar-se Plebeu
def tnormal(player):
    dado = random.randint(1, 100)
    if dado <= 7:
        player.add_attribute("forca", 1)
        printBonito("Ganhas +1 Força!")
    elif dado <= 14:
        player.add_attribute("destreza", 1)
        printBonito("Ganhas +1 Destreza!")
    elif dado <= 21:
        player.add_attribute("carisma", 1)
        printBonito("Ganhas +1 Carisma!")
    elif dado <= 28:
        atributo = random.choice(["forca", "destreza", "carisma"])
        player.add_attribute(atributo, 3)
        printBonito(f"Ganhas +3 {nomes_stats[atributo]}!")
    elif dado <= 34:
        atributo = random.choice(["forca", "destreza", "carisma"])
        player.subtract_attribute(atributo, 2)
        printBonito(f"Perdes 2 {nomes_stats[atributo]}!")
    elif dado <= 40:
        printBonito("Aparecem os 4 cavaleiros do apocalipse e morres!")
        restart()
    elif dado <= 48:
        if player.location == "ruínas":
            printBonito("De repente caíste num buraco para dentro de uma gruta!")
            cenario_gruta(player)
        elif player.location == "gruta":
            printBonito("Ficas assustado com a gruta e corres!\n\nQuando dás por ti, estás no meio da floresta num local muito escuro e com uma névoa muito densa...")
            cenario_sombras(player)
        elif player.location == "sombras":
            printBonito("A névoa começa a ficar cada vez mais densa e sentes-te perdido...\n\nQuando dás por ti, estás no meio das ruínas...")
            cenario_ruinas(player)
        else:
            printBonito("Oh!\nEstás no meio da floresta e não sabes para onde ir... Tens de escolher um caminho!")
            cenario_floresta(player)
    elif dado <= 54:
        player.subtract_attribute("forca", 1)
        printBonito("Perdes 1 Força!")
    elif dado <= 60:
        player.subtract_attribute("carisma", 1)
        printBonito("Perdes 1 Carisma!")
    elif dado <= 66:
        player.subtract_attribute("destreza", 1)
        printBonito("Perdes 1 Destreza!")
    elif dado <= 78:
        printBonito("Deixaste cair o teu porta-chaves favorito. Tens de voltar para o início...")
        cenario_floresta(player)
    elif dado <= 90:
        player.change_attribute("cartao_escola", True)
        printBonito("Ganhas o cartão da escola")
    elif dado <= 92:
        nova_classe = random.choice([Goliardo, Gatuno, Gladiador])
        player.change_class(nova_classe)
        printBonito(f"Tornas-te {nova_classe.name}!")
    elif dado <= 98:
        fim_meh(player)
    else:
        player.change_class(Plebeu)
        printBonito("Tornas-te Plebeu!")

# ===== REGRAS GERAIS =====
class NovoJogo(Exception):
    """Lançada para recomeçar o jogo do zero."""

# Recupera vida sem passar o máximo da classe
def curar(player, quantidade):
    maximo = 15 if player.player_class is Plebeu else 20
    player.attributes.HP = min(player.attributes.HP + quantidade, maximo)

# Pergunta se o jogador quer recomeçar ou sair
def restart():
    while True:
        resposta = inputBonito("\nQueres jogar novamente? (SIM / NÃO)\n> ").strip().lower()
        if resposta in {"sim", "s"}:
            os.system("cls" if os.name == "nt" else "clear")
            raise NovoJogo
        elif resposta in {"não", "nao", "n"}:
            printBonito("Obrigado por jogares!")
            sys.exit()
        else:
            printBonito("Resposta inválida.")

# ===== INÍCIO =====
# Pede a classe e o nome e cria o personagem
def iniciar_jogo():
    printBonito("Escolhe uma classe: Gladiador, Gatuno ou Goliardo")
    escolha_classe = inputBonito("> ").strip().lower()
    player_class = player_classes.get(escolha_classe, Plebeu)
    printBonito("Quem és tu? Escolhe um nome para o teu personagem:")
    nome = inputBonito("> ").strip()
    player = Player(name=nome, player_class=player_class)

    if escolha_classe in player_classes:
        printBonito(f"Parabéns! Tornaste-te num {player.player_class.name}!!!")
    else:
        printBonito("\nEscolha inválida... Tornaste-te num PLEBEU!")

    printBonito(mostrar_stats(player))
    input('Carrega em ENTER para continuar... ')
    printBonito('Acordas num descampado no meio da floresta...')
    printBonito("Que estranho... Sentes algo rijo nas tuas costas... Estás deitado?\nParece que sim. \n\nOlhas à volta e vês uma floresta densa e escura, com árvores altas e grossas, e uma névoa que cobre o chão...")
    return player

# ===== CENÁRIOS =====
# Ponto de partida: três caminhos e um botão misterioso
def cenario_floresta(player):
    player.location = "floresta"
    time.sleep(1)
    printBonito('\nOlhas um pouco à volta e encontras uma placa que aparentemente diz que a floresta divide-se em três caminhos...')
    printBonito('1 - Gruta (da escuridão e soturnidade)')
    printBonito('2 - Sombras (assustadoras e macabras)')
    printBonito('3 - Ruínas (da perdição e do tormento)')
    printBonito('4 - Observar melhor o que te rodeia...')

    caminho = inputBonito('O que fazes?\n> ').strip().lower()

    match caminho:
        case "1" | "gruta":
            cenario_gruta(player)
        case "2" | "sombras":
            cenario_sombras(player)
        case "3" | "ruínas" | "ruinas":
            cenario_ruinas(player)
        case "4" | "observar":
            printBonito("Olhas à volta e vês algo estranho... \nUm botão???\nApertas?")
            resposta_botao = inputBonito("Escolhe: SIM ou NÃO? ").strip().lower()
            if resposta_botao in {"sim", "s"}:
                printBonito("Apertaste o botão e sentes uma sensação estranha... \n\nSentes que algo mudou em ti...")
                if player.player_class is Plebeu:
                    tplebeu(player)
                    printBonito(mostrar_stats(player))
                else:
                    tnormal(player)
                    printBonito(mostrar_stats(player))
                cenario_floresta(player)
            elif resposta_botao in {"não", "nao", "n"}:
                printBonito("Decidiste não apertar o botão e continuas a explorar a floresta...")
                cenario_floresta(player)
            else:
                printBonito("Resposta inválida. Responde SIM ou NÃO.")
                cenario_floresta(player)
        case _:
            printBonito('Opção inválida, tenta novamente.')
            cenario_floresta(player)

# ===== FINAIS =====
# Finais já descobertos. Mantém-se ao jogar novamente, até o programa ser fechado.
finais_descobertos = set()
TOTAL_FINAIS = 4  # BOM, MEH, MAU e CURSED

# Guarda o final alcançado e mostra quantos já foram descobertos
def registar_final(nome):
    finais_descobertos.add(nome)
    printBonito(f"Descobriste {len(finais_descobertos)} de {TOTAL_FINAIS} finais.")

# Melhor final: o jogador sai da floresta
def fim_bom():
    printBonito("Um tempo depois observas algo um pouco estranho, um BURGERKING! \nParece que a floresta chegou ao fim e agora o Rei dos hambúrgueres oferece-te um whopper.\n \nFIM BOM")
    registar_final("BOM")
    restart()

# Fim intermédio: o jogador pode voltar à floresta ou terminar
def fim_meh(player):
    printBonito("Algo fica irritado, manda-te de volta para a floresta e perdes-te!")
    sorte = random.randint(1, 20)
    if sorte <= 5:
        printBonito("Aparentemente, a tua sorte não é grande e começas a sentir a tua pele a queimar...")
        O_SOL_fight(player)
    printBonito("FIM MEH")
    registar_final("MEH")
    while True:
        escolha_final = inputBonito("\nO que queres fazer? 1 - Voltar ao início da floresta (mantendo o teu personagem), 2 - Terminar aqui\n> ").strip().lower()
        if escolha_final == "1":
            os.system("cls" if os.name == "nt" else "clear")
            printBonito("Acordas outra vez no descampado, com a sensação de já teres estado aqui...")
            return cenario_floresta(player)
        elif escolha_final == "2":
            restart()
        else:
            printBonito("Opção inválida.")

# Encontro com os espíritos, que pode acabar em FIM MAU ou FIM CURSED
def fim_cursed(player):
    printBonito("Sentes várias sensações estranhas e ouves vozes macabras... São os espíritos.\n \n")
    escolha_espiritos = inputBonito("Escolhe: 1 - Enfrentar os espíritos, 2 - Aceitar o teu destino\n> ").strip().lower()
    if escolha_espiritos == "1":
        printBonito("Enfrentas os espíritos e eles ficam furiosos! \n \n")
        spiritus_fight(player)
        printBonito("Conseguiste fugir dos espíritos e voltas à floresta...")
        cenario_floresta(player)
    elif escolha_espiritos == "2":
        printBonito("Sentes cócegas?? \n")
        resposta_cocegas = inputBonito("Tens cócegas: SIM ou NÃO? ").strip().lower()
        if resposta_cocegas in {"sim", "s"}:
            printBonito(f"Sentirás cócegas por 100 anos, {player.name}... \n \n")
            printBonito("FIM MAU")
            registar_final("MAU")
            restart()
        elif resposta_cocegas in {"não", "nao", "n"}:
            printBonito("Agora terás de fazer o VAI E VEM eternamente...")
            printBonito("FIM CURSED")
            registar_final("CURSED")
            restart()
        else:
            printBonito("Resposta inválida. Responde SIM ou NÃO.")
            fim_cursed(player)
    else:
        printBonito("Resposta inválida. Responde 1 ou 2.")
        fim_cursed(player)

# Pergunta de Física e Química: acertar dá o FIM BOM
def bom_dia(player):
    printBonito(f"BOOOOOOOOOM DIAAAAAAAAAAAAAA {player.name}!!!")
    printBonito("Tens que fazer uma reação de oxidação-redução com a professora de FQ")
    printBonito("\nNa oxidação, o número de oxidação Aumenta - 1 ou Diminui - 2 ?")

    resposta = inputBonito("\n> ").strip().lower()

    if resposta == "1":
        printBonito("Acertaste e escapaste da gruta com média de 15.4321/20 em Física e Química A!")
        printBonito("Algo agradece o teu esforço e leva-te pela floresta...\n")
        fim_bom()
    else:
        printBonito("Erraste e foste enviado para as ruínas, para seres exorcizado...")
        fim_cursed(player)

# Ruínas: ouvir a floresta, escolher uma música ou tirar uma selfie
def cenario_ruinas(player):
    player.location = "ruínas"
    printBonito('\nEscolheste as ruínas...')
    printBonito('1 - Explorar as ruínas')
    printBonito('2 - Voltar para a floresta')

    escolha_ruinas = inputBonito('O que queres fazer?\n> ').strip().lower()

    match escolha_ruinas:
        case "1" | "explorar":
            printBonito("Explorando as ruínas...")
            escolha_acao = inputBonito("Escolhe uma ação: 1 - Sentar-se a ouvir os sons da floresta, 2 - Deixas-te levar pelo... , 3 - Decides tirar uma selfie\n> ").strip().lower()
            match escolha_acao:
                case "1" | "sentar-se":

                    printBonito("Sentaste-te a ouvir os sons da floresta. Mas sentes-te estranho... Um ardor?")
                    O_SOL_fight(player)
                    printBonito("\nPassado um tempo, sentes uma presença agradável e relaxante. Sentes que algo te empurra para algum lugar, por isso andas.\n")
                    fim_bom()

                case "2" | "deixar-se levar":
                    printBonito("Deixaste-te levar pelo... \nSOM DA MÚSICA! \nO que ouves?")
                    printBonito("1 - Poker Face: Lady Gaga, 2 - Believer: Imagine Dragons, 3 - Sweden: C418 ")
                    escolha_musica = inputBonito("Escolhe uma música\n>  ").strip().lower()
                    match escolha_musica:

                        case "1" | "poker face":
                            if player.attributes.destreza >= 7:
                                printBonito("Escolheste Poker Face! \nComeças a dançar e rapidamente percebes que estás a divar!")
                                printBonito("Os espíritos agradecem a tua performance e ajudam-te a atravessar a floresta.")
                                fim_bom()
                            else:
                                printBonito("Escolheste Poker Face! \nComeças a dançar e rapidamente percebes que não sabes o que estás a fazer!")
                                fim_meh(player)

                        case "2" | "believer":
                            printBonito("Escolheste Believer! \nComeças a ouvir e tentas dançar, mas rapidamente lembras-te das aulas de educação física.\n \nNão és o único com essa lembrança... Algo oprime-te e ouves: \nEste é o teu fim... ")
                            fim_cursed(player)

                        case "3" | "sweden":
                            printBonito("Escolheste Sweden! \nComeças a ouvir e lembras-te de jogar Minecraft e a sua tranquilidade. \nComeças a deambular pela floresta e...")
                            fim_bom()
                        case _:
                            printBonito('Opção inválida, tenta novamente.')
                            if player.player_class is Plebeu:
                                tplebeu(player)
                            else:
                                tnormal(player)
                            cenario_ruinas(player)
                case "3" | "selfie":
                    printBonito("Decidiste tirar uma selfie...")
                    if player.attributes.carisma >= 7:
                        printBonito(f"Uma presença carismática! Estás aqui {player.name}!!!! Eles ficam honrados e guiam-te para a floresta.")
                        fim_bom()
                    else:
                        printBonito("Quem és tu para tirar uma selfie com TAMANHAS entidades???? \nEles oprimem-te e ouves: \nEste é o teu fim... ")
                        fim_cursed(player)

                case _:
                    printBonito('Opção inválida, tenta novamente.')
                    cenario_ruinas(player)

        case "2" | "voltar":
            cenario_floresta(player)
        case _:
            printBonito('Opção inválida, tenta novamente.')
            cenario_ruinas(player)

# Gruta: para passar pela Dª Glória usa-se o cartão, o carisma ou a força ou então pode fazer-se um redox
def cenario_gruta(player):
    player.location = "gruta"
    printBonito("\n--- CAMINHO DA GRUTA ESCURA ---")
    printBonito("\nEntras na gruta e vês duas direções possíveis:")
    printBonito("1 - Ouves um BOMDIA!!!, e segues o som da voz")
    printBonito("2 - Vês a Dª Glória e apercebes-te que precisas de algo...")

    escolha_gruta = inputBonito("O que decides fazer? ").strip().lower()

    if escolha_gruta == "1":
        bom_dia(player)

    elif escolha_gruta == "2":
        printBonito("Ao chegares à Dª Glória, ela pergunta-te se tens o cartão da escola...")
        resposta_cartao = inputBonito("Tens o cartão da escola? SIM OU NÃO? ").strip().lower()

        if resposta_cartao in {"sim", "s"} and player.attributes.cartao_escola:
            printBonito("Mostraste o cartão da escola e a Dª Glória deixa-te passar...!")
            cenario_sombras(player)

        elif resposta_cartao in {"sim", "s", "não", "nao", "n"}:
            if resposta_cartao in {"sim", "s"}:
                printBonito(f"Não tens o cartão da escola {player.name}.")
            else:
                printBonito("Dizes à Dª Glória que não tens o cartão da escola. O que fazes?\n")

            escolha_gloria = inputBonito(
                "1 - Fazer a reação de oxidação-redução, "
                "2 - Usar carisma, "
                "3 - Propor um braço de ferro, "
                "4 - Voltar para a floresta\n> "
            ).strip()

            if escolha_gloria == "1":
                bom_dia(player)

            elif escolha_gloria == "2":
                if player.attributes.carisma >= 7:
                    printBonito(f"A tua personalidade carismática convenceu a Dª Glória. {player.name} desta vez vou deixar-te passar...!")
                    cenario_sombras(player)
                else:
                    printBonito("A tua personalidade NÃO carismática não convenceu a Dª Glória e foste enviado para o BOOOOOMMMMM DIAAAAAA!")
                    bom_dia(player)

            elif escolha_gloria == "3":
                if player.attributes.forca >= 7:
                    dado_braco_de_ferro = random.randint(1, 10)

                    if dado_braco_de_ferro <= 4:
                        printBonito(f"A tua força física convenceu a Dª Glória e ela deixa-te passar...!\nImpressionante {player.name}!")
                        cenario_sombras(player)
                    else:
                        printBonito("A tua força física NÃO convenceu a Dª Glória e foste enviado para o BOOOOOMMMMM DIAAAAAA!")
                        bom_dia(player)
                else:
                    printBonito("A tua força física NÃO convenceu a Dª Glória e foste enviado para o BOOOOOMMMMM DIAAAAAA!")
                    bom_dia(player)

            elif escolha_gloria == "4":
                printBonito("Decidiste voltar para a floresta...\n\nNo entanto, tens uma surpresa desagradável...\n Estás prestes a ser atacado!")
                Baby_Zombie_fight(player)
                printBonito("\nDepois do susto, voltas à floresta...")
                cenario_floresta(player)

            else:
                printBonito("Opção inválida, tenta novamente.")
                cenario_gruta(player)

        else:
            printBonito("Resposta inválida.")
            cenario_gruta(player)

    else:
        printBonito("Opção inválida, tenta novamente.")
        cenario_gruta(player)

# Vale das Sombras: leva aos enigmas dos espíritos
def cenario_sombras(player):
    player.location = "sombras"
    printBonito("\n--- CAMINHO DO VALE DAS SOMBRAS ---")
    printBonito(mostrar_stats(player))

    printBonito("\nEntras no vale coberto de névoa e encontras uma encruzilhada:")
    printBonito("1 - Seguir pelo trilho principal onde a névoa parece mais baixa")
    printBonito("2 - Cortar caminho por entre os arbustos densos e negros")

    escolha_trilho = inputBonito("O que decides fazer?\n> ").strip().lower()

    if escolha_trilho == "1":
        printBonito("Segues caminho pela frente...")

        if player.attributes.destreza >= 7:
            printBonito("Sentes uma presença estranha e fazes o teu melhor para não ser notado.\n")
            printBonito("Mesmo com os teus dotes de destreza, a presença parece saber onde te encontras e continua a aproximar-se!")
            printBonito("Antes de te verem, consegues ouvi-los sussurrar: 'Quem ouve com atenção sabe que não se enterra quem está vivo...'\n")
        else:
            printBonito("Sentes que qualquer coisa não está bem mas continuas a andar...\n")
            time.sleep(0.2)
            printBonito("Sentes uma pressão cada vez maior e começas a correr!")
    elif escolha_trilho == "2":
        if not player.encontrou_cogumelo:
            player.encontrou_cogumelo = True
            printBonito("No meio dos arbustos encontras um cogumelo que brilha no escuro. Sem pensar duas vezes, comes-o...")
            player.add_attribute("carisma", 2)
            printBonito("Sentes-te estranhamente confiante! Ganhas +2 Carisma!")
        printBonito("Depois de andar por algum tempo por entre os arbustos, acabas por voltar ao mesmo sítio...")
        return cenario_sombras(player)
    else:
        printBonito("Opção inválida, tenta novamente.")
        return cenario_sombras(player)

    printBonito("Um grupo de luzes coloridas aparece à tua frente e faz-te parar.\n")
    printBonito("As luzes começam a comunicar-se telepaticamente contigo e, em poucas palavras, fazem-te um enigma:\n")

    enigmasTotilBacano(player)

# Três enigmas; alguns erros podem ser salvos com carisma
def enigmasTotilBacano(player):
    printBonito("O que é que uma impressora disse para a outra?\n")
    printBonito("1 - Impressoras falam...?")
    printBonito("2 - Impressiona-me...?")
    printBonito("3 - Essa folha é tua ou é impressão minha...?")

    resposta_impressora = inputBonito("A resposta é...\n> ").strip()

    if resposta_impressora == "3":
        printBonito("[CERTO] Os espíritos começam a piscar de felicidade!")
    elif resposta_impressora == "2":
        if player.attributes.carisma >= 7:
            printBonito("[CARISMA] A tua resposta não é a esperada... Mas os espíritos sentem-se impressionados pela tua confiança e consideram-te um génio!")
        else:
            printBonito("[ERRADO] Os espíritos pensam por um bocado... e chegam à conclusão que mereces uma outra oportunidade!\n")
            return enigmasTotilBacano(player)
    else:
        printBonito("[DEAD END] Os espíritos calam-se por completo e decidem abandonar-te na escuridão da névoa...")
        fim_meh(player)

    printBonito("Acertaste 1 enigma! Mas os espíritos ainda parecem insatisfeitos...")
    printBonito("Ainda agitados, os espíritos partilham outro enigma:")
    printBonito("Num muro, ainda meio construído, dois tijolos têm uma conversa...")
    printBonito("O que é que um tijolo disse para o outro?")

    printBonito("1 - Há um ciumento entre nós...")
    printBonito("2 - Nada, uh... tijolos não costumam falar...")
    printBonito("3 - Sinto que... a nossa relação precisa de uma definição em concreto...")

    resposta_tijolo = inputBonito("A resposta é...\n> ").strip()

    if resposta_tijolo == "1":
        printBonito("[CERTO] Os espíritos começam a piscar de felicidade!")
    elif resposta_tijolo == "3":
        if player.attributes.carisma >= 7:
            printBonito("[CARISMA] Os espíritos ficam em silêncio por um bocado... Mas acabaram por gostar da tua resposta!")
        else:
            printBonito("[ERRADO] Os espíritos pensam por um bocado... e chegam à conclusão que mereces uma outra oportunidade! Mas vais ter de começar de novo. \n")
            return enigmasTotilBacano(player)
    else:
        printBonito("[DEAD END] Os espíritos calam-se por completo e decidem abandonar-te na escuridão da névoa...")
        fim_meh(player)

    printBonito("Woah! 2 enigmas corretos! Mas os espíritos continuam insatisfeitos.")
    printBonito("Assim, como se fosse o último (talvez porque seja), eles fazem mais um enigma:")
    printBonito("Se um avião cair na fronteira entre Alemanha e França, onde se enterram os sobreviventes?")

    printBonito("1 - No seu respetivo país de origem ou no país que os seus familiares decidirem!")
    printBonito("2 - Acho que depende. Seria necessário discutir com os governos sobre onde deveriam ser enterrados.")
    printBonito("3 - huh?")

    resposta_aviao = inputBonito("A resposta é...\n> ").strip()

    if resposta_aviao == "1" or resposta_aviao == "2" or resposta_aviao == "3":
        printBonito('Os espíritos param. "Como assim? Não ouviste?" perguntam')
        printBonito("Se um avião cair na fronteira entre Alemanha e França, onde se enterram os sobreviventes?")

        printBonito("1 - Como assim enterrar sobreviventes?")
        printBonito("2 - ...?")

        resposta_sobreviventes = inputBonito("A resposta é...\n> ").strip()

        if resposta_sobreviventes == "1":
            printBonito("[CORRETO] Os espíritos aplaudem a tua atenção e finalmente sentem-se satisfeitos!")
        else:
            printBonito(f"[DEAD END] O puro facto de teres de continuar a pensar sobre isto fala muito sobre ti, {player.name}...")
            printBonito("Os espíritos ficam indignados...")
            spiritus_fight(player)
            return cenario_floresta(player)
    elif player.attributes.carisma >= 7:
        printBonito("[CARISMA] Os espíritos riem-se de ti. Aparentemente achavam que estavas a fazer uma piada, por isso deixam-te refazer os enigmas...")
        return enigmasTotilBacano(player)
    else:
        printBonito("[DEAD END] Os espíritos param de se mexer e decidem abandonar-te. \n\nAparentemente não tens a atenção necessária para resolver enigmas...")
        printBonito("Os espíritos mandam-te para a luz! Ficas desnorteado e encadeado...\nAlgo diz que não devias estar aqui...\n")
        O_SOL_fight(player)
        return cenario_floresta(player)

    printBonito("Conseguiste! 3 enigmas totalmente corretos! Sem enganos nenhuns!")
    printBonito("Agora, com a total confiança e admiração pela tua sabedoria, os espíritos decidem guiar-te pelo caminho nebuloso...")
    fim_bom()

# ===== COMBATES =====
# Cada classe guarda a vida (HP) e a paciência de um inimigo.
# Os valores são repostos no início de cada combate.
class O_SOL:
    HP_inimigo = 100

class spiritus:
    HP_inimigo = 100000000
    Paciência_inimigo = 5

class Baby_Zombie:
    HP_inimigo = 15
    Paciência_inimigo = 10

# Combate contra os espíritos: atacar, defender (gasta a paciência deles) ou fugir
def spiritus_fight(player):
    printBonito("Achavas que eles eram passivos?... \n\nEles NÃO são e estão fartos de serem ignorados! \n\n")
    printBonito("Estás agora numa batalha com os spiritus!")
    printBonito(f"SPIRITUS VS {player.name}!")
    printBonito(mostrar_stats(player))
    defesa = False
    spiritus.HP_inimigo = 100000000
    spiritus.Paciência_inimigo = 5
    while player.HP > 0 and spiritus.HP_inimigo > 0 and spiritus.Paciência_inimigo > 0:
        printBonito(f"HP atual: {player.HP}")
        acao_combate = inputBonito("Escolhe uma ação: atacar, defender, fugir\n> ").strip().lower()

        if acao_combate == "atacar":
            dano = max(1, random.randint(1, 5) + player.attributes.forca)
            spiritus.HP_inimigo -= dano
            printBonito(f"Atacaste e causaste {dano} de dano!")
            Ataque_Spiritus(player, defesa)
            defesa = False
        elif acao_combate == "defender":
            spiritus.Paciência_inimigo -= 1
            defesa = True
            printBonito("Defendeste e reduziste o dano em metade do próximo ataque!")
            Ataque_Spiritus(player, defesa)
            defesa = False
        elif acao_combate == "fugir":
            printBonito("Tentaste fugir...")
            if random.random() < 0.2:  # 20% de chance de sucesso
                printBonito("Conseguiste fugir com sucesso!")
                return
            else:
                printBonito("Falhaste em fugir! O inimigo ataca!")
                Ataque_Spiritus(player, defesa)
                defesa = False
        else:
            printBonito("Ação inválida. Tenta novamente.")
    if player.HP <= 0:
        printBonito("Perdeste a batalha e morreste...")
        restart()
    if spiritus.Paciência_inimigo <= 0:
        printBonito("O inimigo perdeu a paciência e decidiu ir embora...")
        hp_ganho = int(random.randint(1, 5))
        curar(player, hp_ganho)
        printBonito("Ganhaste " + str(hp_ganho) + " de HP!")
        fim_bom()

# Combate contra o Sol (fugir resulta sempre)
def O_SOL_fight(player):
    printBonito("O teu inimigo é O SOL! \n\nNão meteste protetor solar, pois não?! \n\nEstás agora numa batalha com o SOL!")
    printBonito(f"O SOL VS {player.name}!")
    printBonito(mostrar_stats(player))
    defesa = False
    O_SOL.HP_inimigo = 100
    while player.HP > 0 and O_SOL.HP_inimigo > 0:
        printBonito(f"HP atual: {player.HP}")
        acao_combate = inputBonito("Escolhe uma ação: atacar, defender, fugir\n> ").strip().lower()

        if acao_combate == "atacar":
            dano = max(1, random.randint(1, 5) + player.attributes.forca)
            O_SOL.HP_inimigo -= dano
            printBonito(f"Atacaste e causaste {dano} de dano!")
            Ataque_O_SOL(player, defesa)
            defesa = False
        elif acao_combate == "defender":
            defesa = True
            printBonito("Defendeste e reduziste o dano em metade do próximo ataque!")
            Ataque_O_SOL(player, defesa)
        elif acao_combate == "fugir":
            printBonito("Tentaste fugir para a sombra de uma árvore... \n Parece que foi eficaz! \n\nConseguiste fugir com sucesso!")
            hp_ganho = int(random.randint(1, 5))
            curar(player, hp_ganho)
            printBonito("Ganhaste " + str(hp_ganho) + " de HP!")
            return
        else:
            printBonito("Ação inválida. Tenta novamente.")
    if player.HP <= 0:
        printBonito("Perdeste a batalha e morreste...")
        restart()
    elif O_SOL.HP_inimigo <= 0:
        printBonito("MATASTE O SOL????! \n E AGORA??? \n\nO SOL explodiu e tu também! ;)")
        restart()

# Combate contra o Bebé Zombie (vence-se atacando ou esgotando a paciência)
def Baby_Zombie_fight(player):
    printBonito("O teu inimigo é o famoso Bebé Zombie do Minecraft! \n\nNão há criatura mais irritante à face do planeta Terra! \n\nEstás agora numa batalha com ele!")
    printBonito(f"Bebé Zombie VS {player.name}!")
    printBonito(mostrar_stats(player))
    defesa = False
    Baby_Zombie.HP_inimigo = 15
    Baby_Zombie.Paciência_inimigo = 10
    while player.HP > 0 and Baby_Zombie.HP_inimigo > 0 and Baby_Zombie.Paciência_inimigo > 0:
        printBonito(f"HP atual: {player.HP}")
        acao_combate = inputBonito("Escolhe uma ação: atacar, defender, fugir\n> ").strip().lower()

        if acao_combate == "atacar":
            dano = max(1, random.randint(1, 5) + player.attributes.forca)
            Baby_Zombie.HP_inimigo -= dano
            printBonito(f"Atacaste e causaste {dano} de dano!")
            Ataque_Baby_Zombie(player, defesa)
            defesa = False
        elif acao_combate == "defender":
            Baby_Zombie.Paciência_inimigo -= 1
            defesa = True
            printBonito("Defendeste e reduziste o dano em metade do próximo ataque!")
            Ataque_Baby_Zombie(player, defesa)
            defesa = False
        elif acao_combate == "fugir":
            printBonito("Tentaste fugir...")
            if random.random() < 0.2:  # 20% de chance de sucesso
                printBonito("Conseguiste fugir com sucesso!")
                return
            else:
                printBonito("Falhaste em fugir! O inimigo ataca!")
                Ataque_Baby_Zombie(player, defesa)
                defesa = False
        else:
            printBonito("Ação inválida. Tenta novamente.")
    if player.HP <= 0:
        printBonito("Perdeste a batalha e morreste...")
        restart()
    elif Baby_Zombie.HP_inimigo <= 0:
        printBonito("Conseguiste livrar este mundo do inferno que é esta criatura! \n\nO inimigo não está cá mais para contar a história...")
        hp_ganho = int(random.randint(1, 5))
        curar(player, hp_ganho)
        printBonito("Ganhaste " + str(hp_ganho) + " de HP!")
        return
    elif Baby_Zombie.Paciência_inimigo <= 0:
        printBonito("O inimigo perdeu a paciência e decidiu ir embora...")
        hp_ganho = int(random.randint(1, 5))
        curar(player, hp_ganho)
        printBonito("Ganhaste " + str(hp_ganho) + " de HP!")
        return

# ===== ATAQUES DOS INIMIGOS =====
# Defender reduz o dano dos espíritos
def Ataque_Spiritus(player, defesa=False):
    if defesa:
        dano = random.randint(1,2)
    else:
        dano = random.randint(3,4)
    player.subtract_attribute("HP", dano)
    printBonito(f"O inimigo causou {dano} de dano mental!")

# Queimadura solar
def Ataque_O_SOL(player, defesa=False):
    dano = random.randint(0,1)
    player.subtract_attribute("HP", dano)
    printBonito(f"O inimigo causou {dano} de dano por queimadura solar!")

# Dentadas do Bebé Zombie; defender reduz o dano
def Ataque_Baby_Zombie(player, defesa=False):
    if defesa:
        dano = random.randint(1,3)
    else:
        dano = random.randint(3,6)
    player.subtract_attribute("HP", dano)
    printBonito(f"O inimigo causou {dano} de dano ao morder-te os calcanhares!")

# ===== PROGRAMA PRINCIPAL =====
# Repete o jogo sempre que o jogador pede para jogar novamente
while True:
    try:
        player = iniciar_jogo()
        cenario_floresta(player)
        break
    except NovoJogo:
        continue
