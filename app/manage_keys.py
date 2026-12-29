import argparse
import getpass
import secrets
import sys
from app.database import SessionLocal, create_db_and_tables
from app import models
from app.schemas import ImputUser
from app.utils import exists_key, exists_user, generate_key, generate_user


def mask_key(key: str) -> str:
    if not key:
        return ""
    if len(key) <= 10:
        return key[:2] + "..." + key[-2:]
    return f"{key[:6]}...{key[-4:]}"


def cmd_create(args):
    create_db_and_tables()
    db = SessionLocal()
    try:
        usuario = args.usuario.strip()
        if len(usuario) < 3:
            print("❌ Error: El nombre de usuario debe tener al menos 3 caracteres.", file=sys.stderr)
            sys.exit(1)

        if exists_user(usuario, db):
            print(f"❌ Error: El usuario '{usuario}' ya existe.", file=sys.stderr)
            sys.exit(1)

        custom_key = args.llave.strip() if args.llave and args.llave.strip() else None
        if custom_key and exists_key(custom_key, db):
            print("❌ Error: La llave especificada ya está asignada a otro usuario.", file=sys.stderr)
            sys.exit(1)

        generated_pwd = False
        if args.clave:
            clave = args.clave
        elif args.auto_clave:
            clave = secrets.token_urlsafe(18)
            generated_pwd = True
        else:
            if not sys.stdin.isatty():
                print(
                    "❌ Error: Sin TTY interactivo debes pasar --auto-clave o --clave.",
                    file=sys.stderr,
                )
                sys.exit(1)
            clave = getpass.getpass(f"Clave para '{usuario}' (mín. 6 caracteres): ")
            confirm = getpass.getpass("Confirmar clave: ")
            if clave != confirm:
                print("❌ Error: Las claves no coinciden.", file=sys.stderr)
                sys.exit(1)

        if len(clave) < 6:
            print("❌ Error: La clave debe tener al menos 6 caracteres.", file=sys.stderr)
            sys.exit(1)

        usr = generate_user(
            ImputUser(usuario=usuario, clave=clave),
            db,
            custom_key=custom_key,
            habilitado=not args.disabled,
            superuser=args.superuser,
        )
        print("✅ Usuario y llave registrados exitosamente:")
        print(f"   ID        : {usr.id}")
        print(f"   Usuario   : {usr.usuario}")
        print(f"   Llave     : {usr.llave}")
        print(f"   Habilitado: {usr.habilitado}")
        print(f"   Superuser : {usr.superuser}")
        if generated_pwd:
            print(f"   Clave autogenerada (guárdala si usarás /auth/regenerar/): {clave}")
    finally:
        db.close()


def cmd_list(args):
    create_db_and_tables()
    db = SessionLocal()
    try:
        users = db.query(models.UserValidation).order_by(models.UserValidation.id.asc()).all()
        if not users:
            print("ℹ️ No hay usuarios/llaves registrados en la base de datos.")
            return
        header = f"{'ID':<5} {'USUARIO':<24} {'HABILITADO':<12} {'SUPERUSER':<10} {'LLAVE'}"
        print(header)
        print("-" * len(header) + "-" * 32)
        for u in users:
            shown_key = u.llave if args.show_keys else mask_key(u.llave)
            print(f"{u.id:<5} {u.usuario:<24} {str(u.habilitado):<12} {str(u.superuser):<10} {shown_key}")
    finally:
        db.close()


def cmd_toggle(args, enabled: bool):
    db = SessionLocal()
    try:
        user = (
            db.query(models.UserValidation)
            .filter(models.UserValidation.usuario == args.usuario.strip())
            .first()
        )
        if not user:
            print(f"❌ Error: Usuario '{args.usuario}' no encontrado.", file=sys.stderr)
            sys.exit(1)
        user.habilitado = enabled
        db.commit()
        estado = "HABILITADA" if enabled else "DESHABILITADA (revocada)"
        print(f"✅ La llave del usuario '{user.usuario}' ahora está {estado}.")
    finally:
        db.close()


def cmd_set_key(args):
    db = SessionLocal()
    try:
        user = (
            db.query(models.UserValidation)
            .filter(models.UserValidation.usuario == args.usuario.strip())
            .first()
        )
        if not user:
            print(f"❌ Error: Usuario '{args.usuario}' no encontrado.", file=sys.stderr)
            sys.exit(1)

        new_key = args.llave.strip() if args.llave and args.llave.strip() else generate_key()
        existing = (
            db.query(models.UserValidation)
            .filter(
                models.UserValidation.llave == new_key,
                models.UserValidation.id != user.id,
            )
            .first()
        )
        if existing:
            print("❌ Error: Esa llave ya pertenece a otro usuario.", file=sys.stderr)
            sys.exit(1)

        user.llave = new_key
        db.commit()
        print(f"✅ Llave actualizada para '{user.usuario}':")
        print(f"   Nueva llave: {user.llave}")
    finally:
        db.close()


def cmd_delete(args):
    db = SessionLocal()
    try:
        user = (
            db.query(models.UserValidation)
            .filter(models.UserValidation.usuario == args.usuario.strip())
            .first()
        )
        if not user:
            print(f"❌ Error: Usuario '{args.usuario}' no encontrado.", file=sys.stderr)
            sys.exit(1)
        db.delete(user)
        db.commit()
        print(f"✅ Usuario '{args.usuario}' y su llave fueron eliminados permanentemente.")
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(
        description="Gestión segura de usuarios y llaves (API keys) en PostgreSQL."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_create = sub.add_parser("create", help="Crear usuario con llave nueva o importada")
    p_create.add_argument("--usuario", required=True, help="Nombre identificador del cliente/usuario (ej. n8n_sar)")
    p_create.add_argument("--llave", default=None, help="Llave existente a importar (opcional; si se omite genera UUID)")
    p_create.add_argument("--clave", default=None, help="Clave del usuario (opcional; si se omite se solicita oculta)")
    p_create.add_argument("--auto-clave", action="store_true", help="Generar clave aleatoria segura automáticamente")
    p_create.add_argument("--disabled", action="store_true", help="Crear inicialmente deshabilitado")
    p_create.add_argument("--superuser", action="store_true", help="Marcar como superuser")
    p_create.set_defaults(func=cmd_create)

    p_list = sub.add_parser("list", help="Listar usuarios y estado de sus llaves")
    p_list.add_argument("--show-keys", action="store_true", help="Mostrar las llaves completas sin enmascarar")
    p_list.set_defaults(func=cmd_list)

    p_enable = sub.add_parser("enable", help="Habilitar la llave de un usuario")
    p_enable.add_argument("--usuario", required=True, help="Nombre del usuario")
    p_enable.set_defaults(func=lambda a: cmd_toggle(a, True))

    p_disable = sub.add_parser("disable", help="Deshabilitar/revocar temporalmente la llave de un usuario")
    p_disable.add_argument("--usuario", required=True, help="Nombre del usuario")
    p_disable.set_defaults(func=lambda a: cmd_toggle(a, False))

    p_set_key = sub.add_parser("set-key", help="Rotar o asignar una llave específica a un usuario existente")
    p_set_key.add_argument("--usuario", required=True, help="Nombre del usuario")
    p_set_key.add_argument("--llave", default=None, help="Nueva llave específica (si se omite genera un nuevo UUID)")
    p_set_key.set_defaults(func=cmd_set_key)

    p_delete = sub.add_parser("delete", help="Eliminar permanentemente un usuario y su llave")
    p_delete.add_argument("--usuario", required=True, help="Nombre del usuario")
    p_delete.set_defaults(func=cmd_delete)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
