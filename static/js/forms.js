// Funciones de inicialización y gestión de formularios
document.addEventListener('DOMContentLoaded', function() {
    // Reinicializar selectpicker cuando se abre cualquier modal
    $(document).on('shown.bs.modal', function (e) {
        $('.selectpicker').selectpicker('render');
    });

    // Reinicializar selectpicker después de cargar contenido dinámico
    $(document).on('loaded.bs.modal', function (e) {
        $('.selectpicker').selectpicker('render');
    });

    // Configuración global para todos los selectpicker
    $.fn.selectpicker.defaults = {
        style: 'btn-light',
        size: 10,
        liveSearch: true,
        width: '100%',
        noneSelectedText: 'Selecciona una opción',
        selectedTextFormat: 'count > 3',
        countSelectedText: function (numSelected, numTotal) {
            return (numSelected === numTotal) ? "Todos seleccionados" : "{0} elementos seleccionados";
        }
    };

    // Inicializar todos los selectpicker existentes
    $('.selectpicker').selectpicker();
});