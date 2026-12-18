import os
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-temporal-para-desarrollo")


@app.route("/", methods=["GET", "POST"])
def index():
    if "estudiantes" not in session:
        session["estudiantes"] = []

    if request.method == "POST":
        try:
            nombre = request.form.get("nombre", "").strip()
            nota_medio_ciclo = float(request.form.get("nota_medio_ciclo", ""))
            nota_fin_ciclo = float(request.form.get("nota_fin_ciclo", ""))
            asistencia = float(request.form.get("asistencia", ""))

            if not nombre:
                raise ValueError("Ingrese el nombre y apellido del estudiante.")

            total_estudiantes = len(session["estudiantes"]) + 1

            if asistencia < 75:
                resultado = "El estudiante reprueba por faltas"
                estado = "Reprobado"
                promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2
                promedio_recuperacion = None

            else:
                promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2

                if promedio_ciclo < 4:
                    resultado = "El estudiante reprueba por notas"
                    estado = "Reprobado"
                    promedio_recuperacion = None

                elif promedio_ciclo >= 7:
                    resultado = "El estudiante aprueba con las notas de medio ciclo y fin de ciclo"
                    estado = "Aprobado"
                    promedio_recuperacion = None

                else:
                    nota_recuperacion_texto = request.form.get("nota_recuperacion", "").strip()
                    if nota_recuperacion_texto == "":
                        raise ValueError("Este estudiante necesita una nota de recuperación.")

                    nota_recuperacion = float(nota_recuperacion_texto)
                    promedio_recuperacion = (promedio_ciclo + nota_recuperacion) / 2

                    if promedio_recuperacion >= 7:
                        resultado = "El estudiante aprueba con el examen de recuperación"
                        estado = "Aprobado"
                    else:
                        resultado = "El estudiante reprueba por notas con examen de recuperación"
                        estado = "Reprobado"

            estudiante = {
                "numero": total_estudiantes,
                "nombre": nombre,
                "nota_medio_ciclo": nota_medio_ciclo,
                "nota_fin_ciclo": nota_fin_ciclo,
                "asistencia": asistencia,
                "promedio_ciclo": promedio_ciclo,
                "promedio_recuperacion": promedio_recuperacion,
                "resultado": resultado,
                "estado": estado,
            }

            estudiantes = session["estudiantes"]
            estudiantes.append(estudiante)
            session["estudiantes"] = estudiantes
            session.modified = True
            return redirect(url_for("index"))

        except ValueError as error:
            flash(str(error) or "Revise los datos ingresados.", "error")
        except (TypeError, OverflowError):
            flash("Ingrese valores numéricos válidos en las notas y la asistencia.", "error")

    estudiantes = session.get("estudiantes", [])
    total_estudiantes = len(estudiantes)
    total_aprobados = sum(1 for estudiante in estudiantes if estudiante["estado"] == "Aprobado")
    total_reprobados = sum(1 for estudiante in estudiantes if estudiante["estado"] == "Reprobado")

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        total_estudiantes=total_estudiantes,
        total_aprobados=total_aprobados,
        total_reprobados=total_reprobados,
    )


@app.route("/limpiar", methods=["POST"])
def limpiar():
    session["estudiantes"] = []
    return redirect(url_for("index"))


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto)
