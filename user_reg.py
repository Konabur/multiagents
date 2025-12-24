import subprocess


def register_ejabberd_user(
    username: str,
    password: str,
    domain: str = "localhost",
    container: str = "ejabberd",
) -> bool:
    """
    Регистрирует пользователя в ejabberd через ejabberdctl.
    Возвращает True, если пользователь создан или уже существует.
    """

    cmd = [
        "docker", "exec", container,
        "bin/ejabberdctl",
        "register",
        username,
        domain,
        password,
    ]

    try:
        subprocess.run(
            cmd,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True

    except subprocess.CalledProcessError:
        # Пользователь уже существует или другая ошибка
        return False

def register_agents(
    usernames: list[str],
    password: str,
    domain: str = "localhost",
    container: str = "ejabberd",
):
    for username in usernames:
        ok = register_ejabberd_user(username, password, domain, container)
        if ok:
            print(f"[OK] {username}@{domain}")
        else:
            print(f"[SKIP] {username}@{domain} (already exists?)")

if __name__ == "__main__":
    users = ["supervisor"] + [f"agent{i}" for i in range(10)]
    register_agents(users, password="password")
