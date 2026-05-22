import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from configs import BaseConfig


def generate_rsa_key_pair():
    """生成RSA密钥对并保存到项目根目录"""

    private_key_path = BaseConfig.rsa_private_key_path
    public_key_path = BaseConfig.rsa_public_key_path

    private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048, backend=default_backend()
    )

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    with open(private_key_path, "wb") as f:
        f.write(private_pem)

    with open(public_key_path, "wb") as f:
        f.write(public_pem)


def check_rsa_keys_exist():
    """检查RSA密钥对文件是否已存在"""

    return os.path.exists(BaseConfig.rsa_private_key_path) and os.path.exists(
        BaseConfig.rsa_public_key_path
    )


if __name__ == "__main__":
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    import questionary

    console = Console()

    custom_style = questionary.Style(
        [
            ("qmark", "fg:#FFD700 bold"),
            ("question", "bold cyan"),
            ("answer", "bold green"),
            ("pointer", "fg:#FFD700 bold"),
            ("highlighted", "fg:#00FFFF bold"),
            ("selected", "fg:#00FF00 bold"),
            ("instruction", "fg:#888"),
        ]
    )

    title = Text("RSA密钥对生成工具", style="bold cyan")
    subtitle = Text("cj-zhgd-admin", style="dim")
    console.print(
        Panel(title, subtitle=subtitle, border_style="bright_blue", padding=(1, 2))
    )

    if check_rsa_keys_exist():
        console.print("\n[dim]请确认以下安全密钥操作：[/dim]\n")
        confirm_override = questionary.confirm(
            f"检测到已存在RSA密钥对文件，是否重新生成并覆盖？",
            default=False,
            style=custom_style,
        ).ask()

        if confirm_override:
            try:
                generate_rsa_key_pair()
                console.print(
                    Panel(
                        Text(
                            f"已重新生成RSA密钥对\n    私钥: {BaseConfig.rsa_private_key_path}\n    公钥: {BaseConfig.rsa_public_key_path}",
                            style="green",
                        ),
                        title="[bold green]\u2713 生成成功[/bold green]",
                        border_style="bright_green",
                        padding=(1, 2),
                    )
                )
            except Exception as e:
                console.print(
                    Panel(
                        Text(f"生成失败: {str(e)}", style="red"),
                        title="[bold red]\u2717 生成失败[/bold red]",
                        border_style="bright_red",
                        padding=(1, 2),
                    )
                )
        else:
            console.print(
                Panel(
                    Text(
                        f"保留现有密钥文件\n    私钥: {BaseConfig.rsa_private_key_path}\n    公钥: {BaseConfig.rsa_public_key_path}",
                        style="dim",
                    ),
                    title="[bold dim]已取消[/bold dim]",
                    border_style="dim",
                    padding=(1, 2),
                )
            )
    else:
        console.print("\n[dim]检测到当前项目根目录中不存在RSA密钥对文件，正在自动生成...[/dim]\n")
        try:
            generate_rsa_key_pair()
            console.print(
                Panel(
                    Text(
                        f"已自动生成RSA密钥对\n    私钥: {BaseConfig.rsa_private_key_path}\n    公钥: {BaseConfig.rsa_public_key_path}",
                        style="green",
                    ),
                    title="[bold green]\u2713 生成成功[/bold green]",
                    border_style="bright_green",
                    padding=(1, 2),
                )
            )
        except Exception as e:
            console.print(
                Panel(
                    Text(f"生成失败: {str(e)}", style="red"),
                    title="[bold red]\u2717 生成失败[/bold red]",
                    border_style="bright_red",
                    padding=(1, 2),
                )
            )