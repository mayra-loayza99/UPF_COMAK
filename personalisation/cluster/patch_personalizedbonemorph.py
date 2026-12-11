# Parametrizacion para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\personalizedbonemorph.py (1542 lineas); cambios: ver docstring. Se entrega como parche (no copia completa) para evitar errores de transcripcion.
"""Genera la copia Correfoc de personalizedbonemorph.py a partir del original.

Unico cambio: la linea 4 original
    LoadOpenSimLibraryExact(r'D:\\mayra\\envs\\comak43\\Lib\\site-packages\\osimProcessing\\opensim-jam\\osimJAMPlugin.dll')
se sustituye por
    import os as _os; LoadOpenSimLibraryExact(_os.environ['JAM_PLUGIN'])   (con error claro si falta JAM_PLUGIN)
El resto del fichero se copia byte a byte.

Uso:  python patch_personalizedbonemorph.py <personalizedbonemorph.py original> <destino>
Aborta si la linea 4 no es exactamente la esperada o si el destino ya existe.
"""
import os
import sys

EXPECTED = r"LoadOpenSimLibraryExact(r'D:\mayra\envs\comak43\Lib\site-packages\osimProcessing\opensim-jam\osimJAMPlugin.dll')"
NEW = ("import os as _os\n"
       "if not _os.environ.get('JAM_PLUGIN'):\n"
       "    raise SystemExit('ERROR: environment variable JAM_PLUGIN is not set (path to osimJAMPlugin .so)')\n"
       "LoadOpenSimLibraryExact(_os.environ['JAM_PLUGIN'])")

if len(sys.argv) != 3:
    sys.exit(__doc__)
src, dst = sys.argv[1], sys.argv[2]
if os.path.exists(dst):
    sys.exit("Destination exists, not overwritten: " + dst)
with open(src, "rb") as f:
    raw = f.read()
text = raw.decode("utf-8")
lines = text.splitlines(keepends=True)
if lines[3].rstrip("\r\n") != EXPECTED:
    sys.exit("Line 4 is not the expected LoadOpenSimLibraryExact line: " + repr(lines[3]))
eol = lines[3][len(lines[3].rstrip("\r\n")):]
lines[3] = NEW.replace("\n", eol or "\n") + (eol or "\n")
with open(dst, "wb") as f:
    f.write("".join(lines).encode("utf-8"))
print("Written", dst)
