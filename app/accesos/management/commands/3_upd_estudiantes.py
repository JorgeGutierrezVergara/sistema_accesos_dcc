"""
Comando OPTIMIZADO para actualizar estudiantes desde Mufasa
Reducido de ~920 requests a solo 2-10 requests

Guardar en: app/accesos/management/commands/3_upd_estudiantes.py
"""
import logging
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from accesos.functions import get_mufasa_data, grouper
from accesos.models import Parametro, Programa, Student

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Actualiza los grupos automáticos de Estudiantes si están activos en sus carreras"

    def add_arguments(self, parser):
        parser.add_argument(
            '--batch-size',
            type=int,
            default=100,
            help='Cantidad de RUTs por consulta (default: 100)'
        )

    def handle(self, *args, **options):
        batch_size = options['batch_size']
        
        periodo_actual = Parametro.objects.get(identificador="periodo_actual").valor
        print(f"Actualizando estudiantes para el periodo {periodo_actual}")

        # Obtener programas válidos
        programas = Programa.objects.all()
        id_programas = list(map(int, programas.values_list("mufasa_id", flat=True)))
        
        print(f"Programas configurados: {len(id_programas)}")

        # ============================================
        # REQUEST 1: Obtener todas las carreras_alumnos
        # ============================================
        print("\n[1/2] Consultando carreras_alumnos...")
        carreras_alumnos = get_mufasa_data("/carreras_alumnos")
        
        # Filtrar solo los de programas válidos
        ruts_alumnos = set()
        for ca_alu in carreras_alumnos:
            carrera_id = ca_alu["id_carrera"]
            if carrera_id not in id_programas:
                continue
            rut_alumno = ca_alu["rut"]
            ruts_alumnos.add(rut_alumno)

        total_ruts = len(ruts_alumnos)
        print(f"Total de RUTs encontrados: {total_ruts}")

        if total_ruts == 0:
            print("⚠️  No hay estudiantes para actualizar")
            return

        # ============================================
        # REQUEST 2+: Obtener personas EN LOTES
        # ============================================
        print(f"\n[2/2] Consultando personas en lotes de {batch_size}...")
        
        todas_personas = []
        lotes = list(grouper(ruts_alumnos, batch_size))
        total_lotes = len(lotes)
        
        for i, lote_ruts in enumerate(lotes, 1):
            # Construir query string con múltiples RUTs
            ruts_query = "&".join([f"rut[]={int(rut)}" for rut in lote_ruts])
            
            print(f"  Lote {i}/{total_lotes} ({len(lote_ruts)} RUTs)...", end=" ")
            
            try:
                personas_lote = get_mufasa_data(f"/personas?{ruts_query}")
                todas_personas.extend(personas_lote)
                print(f"✓ {len(personas_lote)} personas obtenidas")
            except Exception as e:
                print(f"✗ Error: {e}")
                logger.error(f"Error al obtener lote {i}: {e}")
                continue

        print(f"\n✅ Total de personas obtenidas: {len(todas_personas)}")

        # ============================================
        # Crear/Actualizar estudiantes en la BD
        # ============================================
        print("\n[3/3] Creando/actualizando estudiantes en BD...")
        
        creados = 0
        actualizados = 0
        errores = 0

        for persona in todas_personas:
            try:
                # Construir nombre completo
                nombre = f"{persona.get('nombre1', '')} {persona.get('nombre2', '')} {persona.get('apellido1', '')} {persona.get('apellido2', '')}".strip()
                email = persona.get("email", f"{persona['rut']}@sinemail.cl")
                
                # Calcular dígito verificador
                rut_alumno = str(persona["rut"])
                split_rut = list(rut_alumno)
                split_rut.reverse()
                serie = [2, 3, 4, 5, 6, 7]
                
                for j in range(len(split_rut)):
                    split_rut[j] = int(split_rut[j]) * serie[j % len(serie)]
                
                total = sum(split_rut)
                dv = 11 - (total % 11)
                rut_final = f"{rut_alumno}{dv if dv < 10 else 'K' if dv == 10 else 0}"
                
                # Crear o actualizar estudiante
                estudiante, created = Student.objects.update_or_create(
                    RUT=rut_final,
                    defaults={
                        "name": nombre.title(),
                        "email": email.lower(),
                        "is_student": 1,
                        "is_local": False,
                        "is_regular": True,
                        "is_DCC": True,
                        "slug_name": slugify(nombre),
                    },
                )
                
                if created:
                    creados += 1
                    if creados <= 5:  # Solo mostrar los primeros 5
                        logger.info(f"✅ Creado: {estudiante.name} ({estudiante.RUT})")
                else:
                    actualizados += 1
                    if actualizados <= 5:  # Solo mostrar los primeros 5
                        logger.info(f"🔁 Actualizado: {estudiante.name} ({estudiante.RUT})")
                        
            except Exception as e:
                errores += 1
                logger.error(f"❌ Error procesando persona {persona.get('rut', 'DESCONOCIDO')}: {e}")
                continue

        # Resumen final
        print("\n" + "="*60)
        print("RESUMEN DE ACTUALIZACIÓN")
        print("="*60)
        print(f"Total de requests a Mufasa: ~{1 + total_lotes} requests")
        print(f"Estudiantes creados:        {creados}")
        print(f"Estudiantes actualizados:   {actualizados}")
        print(f"Errores:                    {errores}")
        print(f"Total procesados:           {creados + actualizados}")
        print("="*60)
        
        if errores > 0:
            self.stdout.write(self.style.WARNING(f"\n⚠️  Hubo {errores} errores. Revisa los logs."))
        else:
            self.stdout.write(self.style.SUCCESS("\n✅ Actualización completada exitosamente"))