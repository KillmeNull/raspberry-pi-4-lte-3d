"""Экспорт сборки в STEP (export/raspberry-pi-4-lte.step).

Запуск:  python scripts\\export_step.py   (после изменений модели)
"""
from lib import kompas_lib as k
from lib.output import export_file
from lib.project_paths import ASSEMBLY, STEP


def main():
    kompas, app, api7 = k.connect()
    k.close_saved(kompas, app)
    k.open_assembly(app, ASSEMBLY)
    doc = kompas.ActiveDocument3D()
    param = doc.AdditionFormatParam()
    param.Init()
    param.format = 3          # STEP
    param.stepType = 214      # Фактическая схема указана в FILE_SCHEMA файла STEP.
    export_file(STEP, lambda path: doc.SaveAsToAdditionFormat(path, param))
    print("STEP:", STEP)


if __name__ == "__main__":
    main()
