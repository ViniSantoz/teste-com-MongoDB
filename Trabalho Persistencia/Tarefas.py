from pymongo import MongoClient
from bson.objectid import ObjectId

# Constantes para a conexão com o MongoDB
MONGO_USER = "191508"
MONGO_PASSWORD = "191508"
MONGO_HOST = "10.0.237.41" # {"acesso_interno": "10.0.237.41", "acesso_externo": "177.67.253.61"}  
MONGO_PORT = 27017
MONGO_DB_NAME = "191508"

# Conexão com autenticação usando constantes
client = MongoClient(f"mongodb://{MONGO_USER}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DB_NAME}")

db = client[MONGO_DB_NAME]

# Coleção de artistas (contém álbuns e músicas agregados)
projetos = db["projetos"]

# funcões
def criar_projeto():
    titulo = input("Titulo do Projeto: ")
    descricao = input("Descrição: ")
    data_inicio = int(input("Data de Início: "))
    novo_projeto = {"titulo": titulo, "descricao": descricao, "data_inicio": data_inicio, "tarefas": []}
    projetos.insert_one(novo_projeto)
    print(f"Projeto {titulo} adicionado com sucesso!")

def criar_tarefa():
    listar_projetos()
    projeto_id = input("ID do Projeto: ")
    descricao = input("Descricao da Tarefa: ")
    responsavel = input("Responsavel da Tarefa: ")
    data_entrega = int(input("Data de Entrega: "))
    nova_tarefa = {"_id": ObjectId(), "descricao": descricao, "responsavel": responsavel,"data_entrega":data_entrega, "coordenador": []}
    
    projetos.update_one(
        {"_id": ObjectId(projeto_id)},
        {"$push": {"tarefas": nova_tarefa}}
    )
    print(f"Tarefa {descricao} adicionado ao projeto {projeto_id} com sucesso!")

def criar_coordenador():
    nome = input("Nome do Coordenador: ")
    idade = input("Idade: ")
    novo_coordenador = {"_id": ObjectId(), "nome": nome, "idade": idade}
    
    print(f"Coordenador {nome} adicionado com sucesso!")

def listar_projetos():
    print("\nProjetos:")
    for projeto in projetos.find():
        print(f"{projeto['_id']} - {projeto['titulo']} ({projeto['descricao']}, {projeto['data_inicio']})")

def listar_coordenadores():
    print("\nCoordenadores:")
    for coordenador in coordenadores.find():
        print(f"{coordenador['_id']} - {coordenador['nome']} ({coordenador['idade']})")

def listar_tarefas_por_projeto():
    listar_projetos()
    projeto_id = input("ID do Projeto: ")
    projeto = projetos.find_one({"_id": ObjectId(projeto_id)})
    
    if projeto:
        print(f"\nTarefas do Projeto {projeto['titulo']}:")
        for tarefa in projeto.get("tarefas", []):
            print(f"{tarefa['_id']} - {tarefa['descricao']} ({tarefa['data_entrega']})")
    else:
        print("Projeto não encontrado.")

def listar_coordenador_por_tarefa():
    listar_tarefas_por_projeto()
    projeto_id = input("ID do Projeto: ")
    tarefa_id = input("ID do Tarefa: ")
    projeto = projetos.find_one({"_id": ObjectId(projeto_id), "tarefa._id": ObjectId(tarefa_id)})
    
    if projeto:
        tarefa = next((tarefa for tarefa in projeto.get("tarefas", []) if tarefa["_id"] == ObjectId(tarefa_id)), None)
        if tarefa:
            print(f"\nCoordenador do Tarefa {tarefa['descricao']}:")
            for coordenador in tarefa.get("coordenador", []):
                print(f"{coordenador['_id']} - {coordenador['nome']} ({coordenador['idade']})")
        else:
            print("Tarefa não encontrado.")
    else:
        print("Projeto ou tarefa não encontrado.")

def atualizar_projeto():
    listar_projetos()
    projeto_id = input("ID do Projeto a ser atualizado: ")
    novo_titulo = input("Novo Titulo: ")

    resultado = projetos.update_one({"_id": ObjectId(projeto_id)}, {"$set": {"titulo": novo_titulo}})
    
    if resultado.modified_count > 0:
        print(f"Projeto {projeto_id} atualizado para {novo_titulo}!")
    else:
        print("Nenhum projeto foi atualizado. Verifique o ID informado.")

def atualizar_tarefa():
    listar_tarefas_por_projeto()
    projeto_id = input("ID do Projeto: ")
    tarefa_id = input("ID do Titulo a ser atualizado: ")
    nova_descricao = input("Nova Descrição da Tarefa: ")

    resultado = projetos.update_one(
        {"_id": ObjectId(projeto_id), "tarefas._id": ObjectId(tarefa_id)},
        {"$set": {"tarefas.$.nome": nova_descricao}}
    )
    
    if resultado.modified_count > 0:
        print(f"Tarefa {tarefa_id} atualizado para {nova_descricao}!")
    else:
        print("Nenhum tarefa foi atualizado. Verifique o ID informado.")

def atualizar_coordenador():
    listar_coordenador_por_tarefa()
    coordenador_id = input("ID da Coordenador a ser atualizada: ")
    novo_nome = input("Novo Nome: ")
    nova_idade = input("Nova Idade: ")

    resultado = projetos.update_one(
        {"_id": ObjectId(projeto_id), "tarefa._id": ObjectId(tarefa_id), "tarefa.coordenador._id": ObjectId(coordenador_id)},
        {"$set": {"tarefa.$.coordenador.$[m].nome": novo_nome, "tarefa.$.coordenador.$[m].idade": nova_idade}},
        array_filters=[{"m._id": ObjectId(coordenador_id)}]
    )
    
    if resultado.modified_count > 0:
        print(f"Coordenador {coordenador_id} atualizada para {novo_nome}!")
    else:
        print("Nenhum Coordenador foi atualizada. Verifique o ID informado.")

def deletar_projeto():
    listar_projetos()
    projeto_id = input("ID do Projeto a ser deletado: ")
    projetos.delete_one({"_id": ObjectId(projeto_id)})
    print(f"Projeto {projeto_id} deletado!")

def deletar_tarefa():
    listar_tarefas_por_projeto()
    projeto_id = input("ID do Projeto: ")
    tarefa_id = input("ID do Tarefa a ser deletado: ")

    resultado = projetos.update_one(
        {"_id": ObjectId(projeto_id)},
        {"$pull": {"tarefas": {"_id": ObjectId(tarefa_id)}}}
    )
    
    if resultado.modified_count > 0:
        print(f"Tarefa {tarefa_id} deletado!")
    else:
        print("Nenhum tarefa foi deletado. Verifique o ID informado.")

def deletar_coordenador():
    listar_coordenador_por_tarefa()
    projeto_id = input("ID do Projeto: ")
    tarefa_id = input("ID da Tarefa: ")
    coordenador_id = input("ID do Coordenador a ser deletada: ")

    resultado = projetos.update_one(
        {"_id": ObjectId(projeto_id), "tarefa._id": ObjectId(tarefa_id)},
        {"$pull": {"tarefas.$.coordenador": {"_id": ObjectId(coordenador_id)}}}
    )
    
    if resultado.modified_count > 0:
        print(f"Coordenador {coordenador_id} deletada!")
    else:
        print("Nenhum coordenador foi deletada. Verifique o ID informado.")

# Menu interativo
def menu_principal():
    while True:
        print("\nMenu Principal\n--------------")
        print("1. Criar Projeto")
        print("2. Criar Tarefa")
        print("3. Criar Coordenador\n")
        print("4. Listar Projetos")
        print("5. Listar Tarefas por Projeto")
        print("6. Listar Coordenador por Tarefa\n")
        print("7. Atualizar Projeto")
        print("8. Atualizar Tarefa")
        print("9. Atualizar Coordenador\n")
        print("10. Deletar Projeto")
        print("11. Deletar Tarefa")
        print("12. Deletar Coordenador\n")
        print("0. Sair")
        opcao = input("Escolha uma opção: ")
        
        if opcao == "1":
            criar_projeto()
        elif opcao == "2":
            criar_tarefa()
        elif opcao == "3":
            criar_coordenador()
        elif opcao == "4":
            listar_projetos()
        elif opcao == "5":
            listar_tarefas_por_projeto()
        elif opcao == "6":
            listar_coordenador_por_tarefa()
        elif opcao == "7":
            atualizar_projeto()
        elif opcao == "8":
            atualizar_tarefa()
        elif opcao == "9":
            atualizar_coordenador()
        elif opcao == "10":
            deletar_projeto()
        elif opcao == "11":
            deletar_tarefa()
        elif opcao == "12":
            deletar_coordenador()
        elif opcao == "0":
            print("Fim da execução.")
            break
        else:
            print("Opção inválida. Tente novamente.")

# Executar o menu principal
if __name__ == "__main__":
    menu_principal()

