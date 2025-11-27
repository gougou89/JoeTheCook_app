import browser_cookie3

# Limpiar cookies de Chrome, Firefox y Edge
def limpiar_cookies():
    navegadores = [
        ('Chrome', browser_cookie3.chrome),
        ('Firefox', browser_cookie3.firefox),
        ('Edge', browser_cookie3.edge)
    ]
    for nombre, funcion in navegadores:
        try:
            cookies = funcion()
            for cookie in cookies:
                # browser_cookie3 no permite borrar cookies directamente,
                # pero aquí puedes listar o manipularlas según necesidad
                print(f"{nombre}: {cookie.domain} - {cookie.name}")
            print(f"Cookies de {nombre} listadas correctamente.")
        except Exception as e:
            print(f"No se pudieron obtener cookies de {nombre}: {e}")

if __name__ == "__main__":
    limpiar_cookies()
