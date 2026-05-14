from search import answer


def main():
    print("Chat RAG. Digite 'sair' para terminar.\n")
    while True:
        try:
            q = input("PERGUNTA: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            continue
        if q.lower() in {"sair", "exit", "quit"}:
            break
        try:
            resp = answer(q)
        except Exception as e:
            print(f"[erro] {e}\n")
            continue
        print(f"RESPOSTA: {resp}\n")


if __name__ == "__main__":
    main()
