#!/bin/bash
#
# Synex NVIDIA Helper GUI - Build Script
# Construye el paquete .deb
#

set -e

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PKG_NAME="synex-nvidia-helper-gui"
PKG_VERSION=$(dpkg-parsechangelog -S Version)

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Synex NVIDIA Helper GUI - Build${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Verificar dependencias de build
echo -e "${YELLOW}[1/6]${NC} Verificando dependencias de build..."
for tool in dpkg-buildpackage fakeroot; do
    if ! command -v $tool &> /dev/null; then
        echo -e "${RED}ERROR:${NC} $tool no encontrado"
        echo "Instalar con: sudo apt install build-essential devscripts"
        exit 1
    fi
done
echo -e "${GREEN}✓${NC} Dependencias OK"
echo ""

# Verificar archivos requeridos
echo -e "${YELLOW}[2/6]${NC} Verificando archivos requeridos..."
required_files=(
    "synex_nvidia_helper_gui.py"
    "synex-nvidia-helper-gui"
    "svg/synex-nvidia-helper-gui.svg"
    "ar.synex.nvidia-helper-gui.desktop"
    "debian/changelog"
    "debian/control"
    "debian/copyright"
    "debian/install"
    "debian/rules"
)

for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        echo -e "${RED}ERROR:${NC} Archivo faltante: $file"
        exit 1
    fi
done
echo -e "${GREEN}✓${NC} Todos los archivos presentes"
echo ""

# Limpiar builds anteriores
echo -e "${YELLOW}[3/6]${NC} Limpiando builds anteriores..."
rm -rf debian/.debhelper debian/synex-nvidia-helper-gui debian/files debian/debhelper-build-stamp
rm -f ../${PKG_NAME}_*.deb ../${PKG_NAME}_*.buildinfo ../${PKG_NAME}_*.changes
echo -e "${GREEN}✓${NC} Limpieza completada"
echo ""

# Dar permisos de ejecución
echo -e "${YELLOW}[4/6]${NC} Configurando permisos..."
chmod +x synex_nvidia_helper_gui.py
chmod +x synex-nvidia-helper-gui
chmod +x debian/rules
echo -e "${GREEN}✓${NC} Permisos configurados"
echo ""

# Construir el paquete
echo -e "${YELLOW}[5/6]${NC} Construyendo paquete..."
echo ""
dpkg-buildpackage -us -uc
echo ""
echo -e "${GREEN}✓${NC} Paquete construido exitosamente"
echo ""

# Mostrar resultado
echo -e "${YELLOW}[6/6]${NC} Verificando resultado..."

# Buscar el archivo .deb generado (puede ser _all.deb o _amd64.deb)
DEB_FILE=$(ls ../${PKG_NAME}_${PKG_VERSION}_*.deb 2>/dev/null | head -n1)

if [ -f "$DEB_FILE" ]; then
    echo -e "${GREEN}✓${NC} Paquete generado: $DEB_FILE"
    echo ""
    echo -e "${BLUE}Información del paquete:${NC}"
    dpkg-deb -I "$DEB_FILE" | grep -E "Package:|Version:|Architecture:|Depends:"
    echo ""
    echo -e "${BLUE}Contenido del paquete:${NC}"
    dpkg-deb -c "$DEB_FILE"
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  BUILD COMPLETADO EXITOSAMENTE${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "${BLUE}Para instalar:${NC}"
    echo "  sudo dpkg -i $DEB_FILE"
    echo "  sudo apt install -f  ${YELLOW}(si hay dependencias faltantes)${NC}"
    echo ""
    echo -e "${BLUE}Para probar:${NC}"
    echo "  synex-nvidia-helper-gui"
    echo ""
else
    echo -e "${RED}ERROR:${NC} No se generó el paquete .deb"
    echo "Archivos en ../:"
    ls -lh ../*.deb 2>/dev/null || echo "  (ningún archivo .deb encontrado)"
    exit 1
fi
