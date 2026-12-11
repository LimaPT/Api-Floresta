# Floresta Alentejana
# Feito por Sofia Lima 27, Rafael Matos 25 e Marcelo Antero 20
# Turma 12º 2

import random
import time
import os
import sys

from dataclasses import dataclass, field

# Funções para imprimir texto com efeito de digitação

def printBonito(text="", delay=0.04):
    for char in str(text):
        print(char, end="", flush=True)
        if char in ".!?":
            time.sleep(delay * 3)   # Pausa maior no fim de frase
        elif char == ",":
            time.sleep(delay * 2)   # Pausa breve nas vírgulas
        else:
            time.sleep(delay)
    print()

def inputBonito(prompt="", delay=0.04):
    for char in str(prompt):
        print(char, end="", flush=True)
        if char in ".!?":
            time.sleep(delay * 5)
        elif char == ",":
            time.sleep(delay * 3)
        else:
            time.sleep(delay)
    return input()

#Atributos e classes de personagem

@dataclass
class Attributes:
    forca: int = 0
    destreza: int = 0
    carisma: int = 0
    cartao_escola: bool = field(default=False, repr=False)
    HP: int = 0

@dataclass(frozen=True)
class Class:
    name: str
    base_attributes: Attributes

# Classes de personagem 
Gladiador = Class(name="Gladiador", 
            base_attributes=Attributes (forca =7, carisma =4, destreza =3, cartao_escola=False, HP = 20))
Gatuno = Class(name="Gatuno", 
            base_attributes=Attributes (forca =3, carisma =5, destreza =7, cartao_escola=True, HP = 20))
Goliardo = Class(name="Goliardo", 
            base_attributes=Attributes (forca =3, carisma =7, destreza =5, cartao_escola=False, HP = 20))
Plebeu = Class(name="Plebeu", 
            base_attributes=Attributes (forca =1, carisma =1, destreza =1, cartao_escola=False, HP = 15))

player_classes = {
    "gladiador": Gladiador,
    "gatuno": Gatuno,
    "goliardo": Goliardo,
}

@dataclass
class Player:
    name: str
    player_class: Class
    attributes: Attributes = field(init=False)
    location: str = "floresta"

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

def mostrar_stats(player):
    return (
        "Os teus stats são: \n"
        f" Força ==== {player.attributes.forca},\n "
        f"Destreza ==== {player.attributes.destreza},\n "
        f"Carisma ==== {player.attributes.carisma}\n"
        f"HP ==== {player.attributes.HP}\n"
        + ("E tens o cartão da escola!" if player.attributes.cartao_escola else "")
    )

# Nomes dos stats para mostrar ao jogador
nomes_stats = {"forca": "Força", "destreza": "Destreza", "carisma": "Carisma"}

def tplebeu ():
    tabela = random.randint(1, 100)
    if tabela <= 4:
        player.add_attribute("forca", 1)
        printBonito("Ganhas +1 Força!")
    elif tabela <= 8:
        player.add_attribute("destreza", 1)
        printBonito("Ganhas +1 Destreza!")
    elif tabela <= 12:
        player.add_attribute("carisma", 1)
        printBonito("Ganhas +1 Carisma!")
    elif tabela <= 17:
        stat = random.choice(["forca", "destreza", "carisma"])
        player.add_attribute(stat, 3)
        printBonito(f"Ganhas +3 {nomes_stats[stat]}!")
    elif tabela <= 27:
        stat = random.choice(["forca", "destreza", "carisma"])
        player.subtract_attribute(stat, 2)
        printBonito(f"Perdes 2 {nomes_stats[stat]}!")
    elif tabela <= 35:
        printBonito("Aparecem os 4 cavaleiros do apocalipse e morres!")
        sys.exit()
    elif tabela <= 45:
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
    elif tabela <= 55:
        player.subtract_attribute("forca", 1)
        printBonito("Perdes 1 Força!")
    elif tabela <= 65:
        player.subtract_attribute("carisma", 1)
        printBonito("Perdes 1 Carisma!")
    elif tabela <= 75:
        player.subtract_attribute("destreza", 1)
        printBonito("Perdes 1 Destreza!")
    elif tabela <= 87:
        printBonito("Deixaste cair o teu porta-chaves favorito. Tens de voltar para o início...")
        cenario_floresta(player)
    elif tabela <= 93:
        player.change_attribute("cartao_escola", True)
        printBonito("Ganhas o cartão da escola")
    elif tabela <= 96:
        class_choice = random.choice([Goliardo, Gatuno, Gladiador])
        player.change_class(class_choice)
        printBonito(f"Tornas-te {class_choice.name}!")
    else:
        fim_meh()

def tnormal ():
    tabela = random.randint(1, 100)
    if tabela <= 7:
            player.add_attribute("forca", 1)
            printBonito("Ganhas +1 Força!")
    elif tabela <= 14:
            player.add_attribute("destreza", 1)
            printBonito("Ganhas +1 Destreza!")
    elif tabela <= 21:
            player.add_attribute("carisma", 1)
            printBonito("Ganhas +1 Carisma!")
    elif tabela <= 28:
            stat = random.choice(["forca", "destreza", "carisma"])
            player.add_attribute(stat, 3)
            printBonito(f"Ganhas +3 {nomes_stats[stat]}!")
    elif tabela <= 34:
            stat = random.choice(["forca", "destreza", "carisma"])
            player.subtract_attribute(stat, 2)
            printBonito(f"Perdes 2 {nomes_stats[stat]}!")
    elif tabela <= 40:
            printBonito("Aparecem os 4 cavaleiros do apocalipse e morres!")
            sys.exit()
    elif tabela <= 48:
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
    elif tabela <= 54:
            player.subtract_attribute("forca", 1)
            printBonito("Perdes 1 Força!")
    elif tabela <= 60:
            player.subtract_attribute("carisma", 1)
            printBonito("Perdes 1 Carisma!")
    elif tabela <= 66:
            player.subtract_attribute("destreza", 1)
            printBonito("Perdes 1 Destreza!")
    elif tabela <= 78:
            printBonito("Deixaste cair o teu porta-chaves favorito. Tens de voltar para o início...")
            cenario_floresta(player)
    elif tabela <= 90:
            player.change_attribute("cartao_escola", True)
            printBonito("Ganhas o cartão da escola")
    elif tabela <= 92:
            class_choice = random.choice([Goliardo, Gatuno, Gladiador])
            player.change_class(class_choice)
            printBonito(f"Tornas-te {class_choice.name}!")
    elif tabela <= 98:
            fim_meh()   
    else:
            player.change_class(Plebeu)
            printBonito("Tornas-te Plebeu!")
               
# Início do jogo

printBonito("Escolha uma classe: Gladiador, Gatuno ou Goliardo")
escolha = inputBonito("> ").strip().lower()
player_class = player_classes.get(escolha, Plebeu)
player = Player(name="Jogador", player_class=player_class)

if escolha in player_classes:
    printBonito(f"Parabéns! Tornaste-te num {player.player_class.name}!!!")
else:
    printBonito("\nEscolha inválida... Tornaste-te num PLEBEU!")

printBonito(mostrar_stats(player))
input('Aperte ENTER para continuar... ')
os.system("cls" if os.name == "nt" else "clear")
printBonito('Acordas num descampado no meio da floresta...')

# Primeira Opção
def cenario_floresta(player):
    player.location = "floresta"
    time.sleep(1)
    printBonito('\nEncontras uma placa que aparentemente diz que a floresta divide-se em três caminhos...')
    printBonito('1 - Gruta (da escuridão e soturnidade)')
    printBonito('2 - Sombras (assustadoras e macabras)')
    printBonito('3 - Ruínas (da perdição e do tormento)')
    printBonito('4 - Olhar à volta...')

    path = inputBonito('O que fazes?\n> ').strip().lower()

    match path:
        case "1" | "gruta":
            cenario_gruta(player)
        case "2" | "sombras":
            cenario_sombras(player)
        case "3" | "ruínas" | "ruinas":
            cenario_ruinas(player)
        case "4" | "olhar":
            printBonito("Olhas à volta e vês algo estranho... \nUm botão???\nApertas?")
            choice = inputBonito("Escolhe: SIM ou NÃO? ").strip().lower()
            if choice in {"sim", "s"}:
                printBonito("Apertaste o botão e sentes uma sensação estranha... \n\nSentes que algo mudou em ti...")
                if player.player_class is Plebeu:
                    tplebeu()
                    printBonito(mostrar_stats(player))
                else:
                    tnormal()
                    printBonito(mostrar_stats(player))
                cenario_floresta(player)
            elif choice in {"não", "nao", "n"}:
                printBonito("Decidiste não apertar o botão e continuas a explorar a floresta...")
                cenario_floresta(player)
            else:
                printBonito("Resposta inválida. Responde SIM ou NÃO.")
                cenario_floresta(player)
        case _:
            printBonito('Opção inválida, tenta novamente.')
            cenario_floresta(player)

#Fins
def fim_bom():
    printBonito("Um tempo depois observas algo um pouco estranho, um BURGERKING! \nParece que a floresta chegou ao fim e agora o Rei dos hambúrgueres oferece-te um whopper.\n \nFIM BOM")
    sys.exit()

def fim_meh():
    printBonito("Algo fica irritado, manda-te de volta para a floresta e perdes-te!")
    chance = random.randint(1, 20)
    if chance <= 5:
        printBonito("Aparentemente, a tua sorte não é grande começas a sentir a tua pele a queimar...")
        O_SOL_fight(player)
        sys.exit()
    printBonito("FIM MEH")
    sys.exit()

def fim_cursed():
    printBonito("Sentes várias sensações estranhas e ouves vozes macabras... São os espíritos.\n \n")
    choice = inputBonito("Escolhe: 1 - Enfrentar os espíritos, 2 - Aceitar o teu destino\n> ").strip().lower()
    if choice == "1":
        printBonito("Enfrentas os espíritos e eles ficam furiosos! \n \n")
        spiritus_fight(player)
    elif choice == "2":
        printBonito("Sentes cócegas?? \n")
        choicec = inputBonito("Tens cócegas: SIM ou NÃO? ").strip().lower()
        if choicec in {"sim", "s"}:
            printBonito("Sentirás cócegas por 100 anos...")
            printBonito("FIM MAU")
            sys.exit()
        elif choicec in {"não", "nao", "n"}:
            printBonito("Agora terás de fazer o VAI E VEM eternamente")
            printBonito("FIM CURSED")
            sys.exit()
        else:
            printBonito("Resposta inválida. Responde SIM ou NÃO.")
            fim_cursed()
    else:
        printBonito("Resposta inválida. Responde 1 ou 2.")
        fim_cursed()

#Redox
def bom_dia():
    printBonito("BOOOOOOOOOM DIAAAAAAAAAAAAAA!")
    printBonito("Tens que fazer uma reação de oxidação-redução com a professora de FQ")
    printBonito("\nNa oxidação, o número de oxidação Aumenta - 1 ou Diminui - 2 ?")
    
    resposta = inputBonito("\n> ").strip().lower()
    
    if resposta == "1":
        printBonito("Acertaste e escapaste da gruta com média de 15.4321/20 em Física e Química A!")
        printBonito("Algo agradece o teu esforço e leva-te pela floresta...\n")
        fim_bom()
    else:
        printBonito("Erraste e foste enviado para as ruínas, para seres exorcizado...")
        fim_cursed()

#RUINAS
def cenario_ruinas(player):
    player.location = "ruínas"
    printBonito('\nEscolheste as ruínas...')
    printBonito('1 - Explorar as ruínas')
    printBonito('2 - Voltar para a floresta')

    choicer = inputBonito('O que queres fazer?\n> ').strip().lower()

    match choicer:
        case "1" | "explorar":
            printBonito("Explorando as ruínas...")
            choicer = inputBonito("Escolha uma ação: 1 - Sentar-se a ouvir os sons da floresta, 2 - Deixas-te levar pelo... , 3 - Decides tirar uma selfie\n> ").strip().lower()
            match choicer:
                case "1" | "sentar-se":

                    printBonito("Sentaste-te a ouvir os sons da floresta. Mas sentes-te estranho... Um ardor?")
                    O_SOL_fight(player)
                    printBonito("\nPassado um tempo, sentes uma presença agradável e relaxante. Sentes que algo te empurra para algum lugar, por isso andas.\n")
                    fim_bom()   

                case "2" | "deixar-se levar":
                    printBonito("Deixaste-te levar pelo... \nSOM DA MÚSICA! \nO que ouves?")
                    printBonito("1 - Poker Face: Lady Gaga, 2 - Believer: Imagine Dragons, 3 - Sweden: C418 ")
                    choicem = inputBonito("Escolha uma música\n>  ").strip().lower()
                    match choicem:
                        
                        case "1" | "poker face":
                            if player.attributes.destreza >= 7:
                                printBonito("Escolheste Poker Face! \nComeças a dançar e rapidamente percebes que estás a divar!")
                                printBonito("Os espíritos agradecem a tua performance e ajudam-te a atravessar a floresta.")
                                fim_bom()
                            else:
                                printBonito("Escolheste Poker Face! \nComeças a dançar e rapidamente percebes que não sabes o que estás a fazer!")
                                fim_meh()

                        case "2" | "believer":
                            printBonito("Escolheste Believer! \nComeças a ouvir e tentas dançar, mas rapidamente lembras-te das aulas de educação física.\n \nNão és o único com essa lembrança... Algo oprime-te e ouves: \nEste é o teu fim... ")
                            fim_cursed()

                        case "3" | "sweden":
                            printBonito("Escolheste Sweden! \nComeças a ouvir e lembras-te de jogar Minecraft e a sua tranquilidade. \nComeças a deambular pela floresta e...")
                            fim_bom()
                        case _:
                            printBonito('Opção inválida, tenta novamente.')
                            if player.player_class is Plebeu:
                                tplebeu()
                            else:
                                tnormal()
                            cenario_ruinas(player)
                case "3" | "selfie":
                    printBonito("Decidiste tirar uma selfie...")
                    if player.attributes.carisma >= 7:
                        printBonito("Uma presença carismática! Eles ficam honrados e guiam-te para a floresta.")
                        fim_bom()
                    else:
                        printBonito("Quem és tu para tirar uma selfie com TAMANHAS entidades???? \nEles oprimem-te e ouves: \nEste é o teu fim... ")
                        fim_cursed()

                case _:
                    printBonito('Opção inválida, tenta novamente.')
                    cenario_ruinas(player)

        case "2" | "voltar":
            cenario_floresta(player)
        case _:
            printBonito('Opção inválida, tenta novamente.')
            cenario_ruinas(player)

#GRUTA
def cenario_gruta(player):
    player.location = "gruta"
    printBonito("\n--- CAMINHO DA GRUTA ESCURA ---")
    printBonito("\nEntras na gruta e vês duas direções possíveis:")
    printBonito("1 - Ouves um BOMDIA!!!, e segues o som da voz")
    printBonito("2 - Vês a Dª Glória e apercebes-te que precisas de algo...")

    option_1 = inputBonito("O que decides fazer? ").strip().lower()

    if option_1 == "1":
        bom_dia()

    elif option_1 == "2":
        printBonito("Ao chegares à Dª Glória, ela pergunta-te se tens o cartão da escola...")
        choiced = inputBonito("Tens o cartão da escola? SIM OU NÃO? ").strip().lower()

        if choiced in {"sim", "s"} and player.attributes.cartao_escola:
            printBonito("Mostraste o cartão da escola e deixaram-te passar...!")
            cenario_sombras(player)

        elif choiced in {"sim", "s", "não", "nao", "n"}:
            if choiced in {"sim", "s"}:
                printBonito("Não tens o cartão da escola.")
            else:
                printBonito("Dizes à Dª Glória que não tens o cartão da escola.")

            acao = inputBonito(
                "1 - Fazer a reação de oxidação-redução, "
                "2 - Usar carisma, "
                "3 - Propor um braço de ferro, "
                "4 - Voltar para a floresta\n> "
            ).strip()

            if acao == "1":
                bom_dia()

            elif acao == "2":
                if player.attributes.carisma >= 7:
                    printBonito("A tua personalidade carismática convenceu a Dª Glória e ela deixa-te passar...!")
                    cenario_sombras(player)
                else:
                    printBonito("A tua personalidade NÃO carismática não convenceu a Dª Glória e foste enviado para o BOOOOOMMMMM DIAAAAAA!")
                    bom_dia()

            elif acao == "3":
                if player.attributes.forca >= 7:
                    resultado = random.randint(1, 10)

                    if resultado <= 4:
                        printBonito("A tua força física convenceu a Dª Glória e ela deixa-te passar...!")
                        cenario_sombras(player)
                    else:
                        printBonito("A tua força física NÃO convenceu a Dª Glória e foste enviado para o BOOOOOMMMMM DIAAAAAA!")
                        bom_dia()
                else:
                    printBonito("A tua força física NÃO convenceu a Dª Glória e foste enviado para o BOOOOOMMMMM DIAAAAAA!")
                    bom_dia()

            elif acao == "4":
                printBonito("Decidiste voltar para a floresta...\n\nNo entanto, tens uma surpresa desagradável...\n Estás preste a ser atacado!")
                Baby_Zombie_fight(player)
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

# SOMBRAS DO MAL
def cenario_sombras(player):
    player.location = "sombras"
    printBonito("\n--- CAMINHO DO VALE DAS SOMBRAS ---")
    printBonito(mostrar_stats(player))

    printBonito("\nEntras no vale coberto de névoa e encontras uma encruzilhada:")
    printBonito("1 - Seguir pelo trilho principal onde a névoa parece mais baixa")
    printBonito("2 - Cortar caminho por entre os arbustos densos e negros")

    opt_1s = inputBonito("O que decides fazer?\n> ").strip().lower()

    if opt_1s == "1":
        printBonito("Segues caminho pela frente...")

        if player.attributes.destreza >= 7:
            printBonito("Sentes uma presença estranha e fazes o teu melhor para não ser notado.\n")
            printBonito("Mesmo com os teus dotes de destreza, a presença parece saber onde te encontras e continua a aproximar-se!")
        else:
            printBonito("Sentes que qualquer coisa não está bem mas continuas a andar...\n")
            time.sleep(0.2)
            printBonito("Sentes uma pressão cada vez maior e começas a correr!")
    elif opt_1s == "2":
        printBonito("Depois de andar por algum tempo por entre os arbustos, acabas por voltar ao mesmo sítio...")
        return cenario_sombras(player)
    else:
        printBonito("Opção inválida, tenta novamente.")
        return cenario_sombras(player)

    printBonito("Um grupo de luzes coloridas aparece à tua frente e faz-te parar.\n")
    printBonito("As luzes começam a comunicar-se telepaticamente contigo e, em poucas palavras, fazem-te um enigma:\n")

    enigmasTotilBacano(player)

# ENIGMAS
def enigmasTotilBacano(player):
    printBonito("O que é que uma impressora disse para a outra?\n")
    printBonito("1 - Impressoras falam...?")
    printBonito("2 - Impressiona-me...?")
    printBonito("3 - Essa folha é tua ou é impressão minha...?")

    opt_2s = inputBonito("A resposta é...\n> ").strip()

    if opt_2s == "3":
        printBonito("[CERTO] Os espíritos começam a piscar de felicidade!")
    elif opt_2s == "2":
        if player.attributes.carisma >= 7:
            printBonito("[CARISMA] A tua resposta não é a esperada... Mas os espíritos sentem-se impressionados pela tua confiança e consideram-te um génio!")
        else:
            printBonito("[ERRADO] Os espíritos pensam por um bocado... e chegam à conclusão que mereces uma outra oportunidade!\n")
            return enigmasTotilBacano(player)
    else:
        printBonito("[DEAD END] Os espíritos calam-se por completo e decidem abandonar-te na escuridão da névoa...")
        sys.exit()

    printBonito("Acertaste 1 enigma! Mas os espíritos ainda parecem insatisfeitos...")
    printBonito("Ainda agitados, os espíritos partilham outro enigma:")
    printBonito("Num muro, ainda metade construído, dois tijolos têm uma conversa...")
    printBonito("O que um tijolo falou para o outro?")

    printBonito("1 - Há um ciumento entre nós...")
    printBonito("2 - Nada, uh.. tijolos não costumam falar...")
    printBonito("3 - Sinto que... a nossa relação precisa de uma definição em concreto...")

    opt_3s = inputBonito("A resposta é...\n> ").strip()

    if opt_3s == "1":
        printBonito("[CERTO] Os espíritos começam a piscar de felicidade!")
    elif opt_3s == "3":
        if player.attributes.carisma >= 7:
            printBonito("[CARISMA] Os espíritos ficam em silêncio por um bocado... Mas acabaram por gostar da tua resposta!")
        else:
            printBonito("[ERRADO] Os espíritos pensam por um bocado... e chegam à conclusão que mereces uma outra oportunidade! Mas vais ter de começar de novo. \n")
            return enigmasTotilBacano(player)
    else:
        printBonito("[DEAD END] Os espíritos calam-se por completo e decidem abandonar-te na escuridão da névoa...")
        sys.exit()

    printBonito("Woah! 2 enigmas corretos! Mas os espíritos continuam insatisfeitos.")
    printBonito("Assim, como se fosse o último (talvez porque seja), eles fazem mais um enigma:")
    printBonito("Se um avião cair na fronteira entre Alemanha e França, onde se enterram os sobreviventes?")

    printBonito("1 - No seu respetivo país de origem ou no país que os seus familiares decidirem!")
    printBonito("2 - Acho que depende. Seria necessário discutir com os governos sobre onde deveriam ser enterrados.")
    printBonito("3 - huh?")

    opt_3s = inputBonito("A resposta é...\n> ").strip()

    if opt_3s == "1" or opt_3s == "2" or opt_3s == "3":
        printBonito('Os espíritos param. "como assim? Não ouviste?" perguntam')
        printBonito("Se um avião cair na fronteira entre Alemanha e França, onde se enterram os sobreviventes?")

        printBonito("1 - Como assim enterrar sobreviventes?")
        printBonito("2 - ...?")

        opt_sub3s = inputBonito("A resposta é...\n> ").strip()

        if opt_sub3s == "1":
            printBonito("[CORRETO] Os espíritos aplaudem a tua atenção e finalmente sentem-se satisfeitos!")
        else:
            printBonito("[DEAD END] O puro facto de teres de continuar a pensar sobre isto fala muito sobre ti.")
            printBonito("Os espíritos ficam indignados...")
            spiritus_fight(player)
    elif player.attributes.carisma >= 7:
            printBonito("[CARISMA] Os espíritos riem-se de ti. Aparentemente achavam que estavas a fazer uma piada por isso deixam-te refazer os enigmas...")
            return enigmasTotilBacano(player)
    else:
        printBonito("[DEAD END] Os espíritos param de se mexer e decidem abandonar-te. \n\nAparentemente não tens a atenção necessária para resolver enigmas...")
        printBonito("Os espíritos mandam-te para a luz! Ficas desnorteado e encadeado...\nAlgo diz de não devias estar aqui...\n")
        O_SOL_fight(player)

    printBonito("Conseguiste! 3 enigmas totalmente corretos! Sem enganos nenhuns!")
    printBonito("Agora, com a total confiança e admiração pela tua sabedoria, os espíritos decidem guiar-te pelo caminho nebuloso...")
    fim_bom()

def spiritus_fight(player):
    printBonito("Achavas que eles eram passivos?... \n\nEles NÃO são e estão fartos de serem ignorados! \n\n")
    printBonito("Estás agora numa batalha com os spiritus!")
    printBonito(mostrar_stats(player))
    defesa = False
    spiritus.HP_inimigo = 100000000
    spiritus.Paciência_inimigo = 5
    while player.HP > 0 and spiritus.HP_inimigo > 0 and spiritus.Paciência_inimigo > 0:
        printBonito(f"HP atual: {player.HP}")
        action = inputBonito("Escolhe uma ação: atacar, defender, fugir\n> ").strip().lower()
        
        if action == "atacar":
            damage = random.randint(1, 5) + player.attributes.forca
            spiritus.HP_inimigo -= damage
            printBonito(f"Atacaste e causaste {damage} de dano!")
            Ataque_Spiritus(player, defesa)
            defesa = False
        elif action == "defender":
            spiritus.Paciência_inimigo -= 1
            defesa = True
            printBonito("Defendeste e reduziste o dano em metade do próximo ataque!")
            Ataque_Spiritus(player, defesa)
            defesa = False
        elif action == "fugir":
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
        exit()
    if spiritus.Paciência_inimigo <= 0:
        printBonito("O inimigo perdeu a paciência e decidiu ir embora...")
        x = int(random.randint(1, 5))
        if player.class_name == "Plebeu":
            if player.attributes.HP + x <= 15:
                player.add_attribute(player, "HP", x)
            else:
                player.change_attribute(player, "HP", 15)
        else:
            if player.attributes.HP + x <= 20:
                player.add_attribute(player, "HP", x)
            else:
                player.change_attribute(player, "HP", 20)
        printBonito("Ganhaste " + str(x) + " de HP!")
        fim_bom()

def O_SOL_fight(player):
    printBonito("O teu inimigo é O SOL! \n\nNão meteste protetor solar, pois não?! \n\nEstás agora numa batalha com o SOL!")
    printBonito(mostrar_stats(player))
    defesa = False
    O_SOL.HP_inimigo = 100
    while player.HP > 0 and O_SOL.HP_inimigo > 0:
        printBonito(f"HP atual: {player.HP}")
        action = inputBonito("Escolhe uma ação: atacar, defender, fugir\n> ").strip().lower()
        
        if action == "atacar":
            damage = random.randint(1, 5) + player.attributes.forca
            O_SOL.HP_inimigo -= damage
            printBonito(f"Atacaste e causaste {damage} de dano!")
            Ataque_O_SOL(player, defesa)
            defesa = False
        elif action == "defender":
            defesa = True
            printBonito("Defendeste e reduziste o dano em metade do próximo ataque!")
            Ataque_O_SOL(player, defesa)
        elif action == "fugir":
            printBonito("Tentaste fugir para a sombra de uma árvore... \n Parece que foi eficaz! \n\nConseguiste fugir com sucesso!")
            x = int(random.randint(1, 5))
            if player.class_name == "Plebeu":
                if player.attributes.HP + x <= 15:
                    player.add_attribute(player, "HP", x)
                else:
                    player.change_attribute(player, "HP", 15)
            else:
                if player.attributes.HP + x <= 20:
                    player.add_attribute(player, "HP", x)
                else:
                    player.change_attribute(player, "HP", 20)
            printBonito("Ganhaste " + str(x) + " de HP!")
            return
        else:
            printBonito("Ação inválida. Tenta novamente.")
    if player.HP <= 0:
        printBonito("Perdeste a batalha e morreste...")
        exit()
    elif O_SOL.HP_inimigo <= 0:
        printBonito("MATASTE O SOL????! \n E AGORA??? \n\nO SOL explodiu e tu também! ;)")
        exit()

def Baby_Zombie_fight(player):
    printBonito("O teu inimigo é o famoso Bebé Zombie do Minecraft! \n\nNão há criatura mais irritante à face do planeta Terra! \n\nEstás agora numa batalha com ele!")
    printBonito(mostrar_stats(player))
    defesa = False
    Baby_Zombie.HP_inimigo = 15
    Baby_Zombie.Paciência_inimigo = 10
    while player.HP > 0 and Baby_Zombie.HP_inimigo > 0 and Baby_Zombie.Paciência_inimigo > 0:
        printBonito(f"HP atual: {player.HP}")
        action = inputBonito("Escolhe uma ação: atacar, defender, fugir\n> ").strip().lower()
        
        if action == "atacar":
            damage = random.randint(1, 5) + player.attributes.forca
            Baby_Zombie.HP_inimigo -= damage
            printBonito(f"Atacaste e causaste {damage} de dano!")
            Ataque_Baby_Zombie(player, defesa)
            defesa = False
        elif action == "defender":
            Baby_Zombie.Paciência_inimigo -= 1
            defesa = True
            printBonito("Defendeste e reduziste o dano em metade do próximo ataque!")
            Ataque_Baby_Zombie(player, defesa)
            defesa = False
        elif action == "fugir":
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
            exit()
    elif Baby_Zombie.HP_inimigo <= 0:
            printBonito("Conseguiste livrar este mundo do inferno que é esta criatura! \n\nO inimigo não está cá mais para contar a história...")
            x = int(random.randint(1, 5))
            if player.class_name == "Plebeu":
                if player.attributes.HP + x <= 15:
                    player.add_attribute(player, "HP", x)
                else:
                    player.change_attribute(player, "HP", 15)
            else:
                if player.attributes.HP + x <= 20:
                    player.add_attribute(player, "HP", x)
                else:
                    player.change_attribute(player, "HP", 20)
            printBonito("Ganhaste " + str(x) + " de HP!")
            fim_bom()
    elif Baby_Zombie.Paciência_inimigo <= 0:
            printBonito("O inimigo perdeu a paciência e decidiu ir embora...")
            x = int(random.randint(1, 5))
            if player.class_name == "Plebeu":
                if player.attributes.HP + x <= 15:
                    player.add_attribute(player, "HP", x)
                else:
                    player.change_attribute(player, "HP", 15)
            else:
                if player.attributes.HP + x <= 20:
                    player.add_attribute(player, "HP", x)
                else:
                    player.change_attribute(player, "HP", 20)
            printBonito("Ganhaste " + str(x) + " de HP!")
            fim_bom()

def Ataque_Spiritus(player, defesa=False):
    if defesa:
        damage = random.randint(1,2)
    else:
        damage = random.randint(3,4)
    player.subtract_attribute("HP", damage)
    printBonito(f"O inimigo causou {damage} de dano mental!")

def Ataque_O_SOL(player, defesa=False):
    damage = random.randint(0,1)
    player.subtract_attribute("HP", damage)
    printBonito(f"O inimigo causou {damage} de dano por queimadura solar!")

def Ataque_Baby_Zombie(player, defesa=False):
    if defesa:
        damage = random.randint(1,3)
    else:
        damage = random.randint(3,6)
    player.subtract_attribute("HP", damage)
    printBonito(f"O inimigo causou {damage} de dano ao morder-te os calcanhares!")
class O_SOL:
    HP_inimigo = 100
    Ataque_inimigo = 1
    Paciência_inimigo = 1000000000
class spiritus:
    HP_inimigo = 100000000
    Ataque_inimigo = 3
    Paciência_inimigo = 5
class Baby_Zombie:
    HP_inimigo = 15
    Ataque_inimigo = 5
    Paciência_inimigo = 10

cenario_floresta(player)
