from django.core.management import call_command


def update_api():
    try:
        print("Updating api...")
        call_command("1_upd_periodo_activo")
        call_command("5_upd_programas")
        call_command("3_upd_estudiantes")
        call_command("6_upd_estudiantes_cursosDCC")

        print("Actualización exitosa:")
    except Exception as e:
        print(f"ERROR UPDATING API: {e}")
