import click

from app import app
from models.user import User


def find_user(context, _param, username):
    return User.find(username) or context.fail(f"No user named {username}")


user_argument = click.argument("user", metavar="USERNAME", callback=find_user)


@click.group()
def cli():
    pass


@cli.command("add-user")
@click.argument("first_name")
@click.argument("last_name")
@click.option("--admin", is_flag=True)
def add_user(first_name, last_name, admin):
    user, password = User.create(first_name, last_name, admin)
    click.echo(f"{user.username}  {password}")


@cli.command("reset-password")
@user_argument
def reset_password(user):
    click.echo(f"{user.username}  {user.reset_password()}")


@cli.command("disable-user")
@user_argument
def disable_user(user):
    user.set_active(False)


@cli.command("enable-user")
@user_argument
def enable_user(user):
    user.set_active(True)


@cli.command("list-users")
def list_users():
    for user in User.everyone():
        flags = ["admin" if user.is_admin else "", "active" if user.is_active else "disabled", "avatar" if user.has_avatar else ""]
        click.echo(f"{user.username:<24} {' '.join(filter(None, flags))}")


@cli.command("set-avatar")
@user_argument
@click.argument("picture", type=click.Path(exists=True, dir_okay=False))
def set_avatar(user, picture):
    user.set_avatar(picture)


@cli.command("remove-avatar")
@user_argument
def remove_avatar(user):
    user.remove_avatar()


if __name__ == "__main__":
    with app.app_context():
        cli()
