import sys


def onde_esta():
    if sys.platform != "win32":
        return None
    try:
        import uiautomation as auto

        with auto.UIAutomationInitializerInThread():
            controle = auto.GetFocusedControl()
            for _ in range(4):
                if not controle:
                    break
                padrao = controle.GetPattern(auto.PatternId.TextPattern)
                if padrao:
                    for trecho in padrao.GetSelection():
                        linhas = trecho.GetBoundingRectangles()
                        if linhas:
                            primeira, ultima = linhas[0], linhas[-1]
                            centro = (primeira.left + primeira.right) // 2
                            return (centro, primeira.top, ultima.bottom)
                controle = controle.GetParentControl()
    except Exception as erro:
        print(f"Não achei a posição do texto: {erro}")
    return None
