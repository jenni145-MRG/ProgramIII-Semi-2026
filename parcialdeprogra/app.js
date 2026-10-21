// Lógica de interfaz y control de vistas - usss019125
let listaUsuarios = [];

// Escapa texto antes de insertarlo como HTML
function esc(texto) {
    return $('<div>').text(texto == null ? '' : String(texto)).html();
}

// Envío JSON al servidor (POST /)
function enviar(datos, callback) {
    $.ajax({
        url: '/',
        method: 'POST',
        contentType: 'application/json; charset=utf-8',
        data: JSON.stringify(datos),
        dataType: 'json'
    }).done(callback).fail(xhr => {
        let msg = 'No se pudo comunicar con el servidor';
        if (xhr.responseJSON && xhr.responseJSON.msg) msg = xhr.responseJSON.msg;
        alertify.error(msg);
    });
}

document.addEventListener("DOMContentLoaded", () => {
    cerrarVentana();

    // Verificar si hay sesión activa, sino mostrar login obligatoriamente
    if (!sessionStorage.getItem("sesion_activa")) {
        cargarForm('login');
    } else {
        $("#mainNavbar").removeClass('d-none');
    }

    const mnxImpuestos = document.getElementById('mnxImpuestos');
    if (mnxImpuestos) {
        mnxImpuestos.addEventListener('click', e => {
            const enlace = e.target.closest('[data-form]');
            if (!enlace) return;
            e.preventDefault();
            abrirForm(enlace.dataset.form);
        });
    }

    // Botones de la tabla (delegación de eventos)
    $(document).on('click', '.btn-editar', function() {
        const id = Number($(this).data('id'));
        const u = listaUsuarios.find(x => Number(x.idUsuario) === id);
        if (u) editarUsuario(u);
    });
    $(document).on('click', '.btn-eliminar', function() {
        eliminarUsuario(Number($(this).data('id')));
    });
});

function cargarForm(form, callback) {
    if ($(`#${form} > form`).length <= 0) {
        fetch(`/vistas?form=${encodeURIComponent(form)}`)
            .then(response => {
                if (!response.ok) throw new Error(`HTTP ${response.status}`);
                return response.text();
            })
            .then(ventana => {
                $(`#${form}`).html(ventana).show();
                if (form !== 'login') {
                    $(`#${form} > form`).draggable({ cancel: 'input, button, textarea, select, a, table' });
                }
                inicializarEventosFormulario(form);
                if (callback) callback();
            })
            .catch(error => {
                console.error('Error al cargar formulario:', error);
                alertify.error('No se pudo cargar la ventana');
            });
    } else {
        $(`#${form}`).show();
        if (callback) callback();
    }
}

// Abre una ventana desde el menú
function abrirForm(form) {
    cargarForm(form, () => {
        if (form === 'usuarios') prepararFormUsuario();
        if (form === 'busqueda_usuarios') listarUsuarios($('#inputBusquedaUsuario').val() || '');
    });
}

function cerrarVentana() {
    $(document).off('click.cerrar').on('click.cerrar', '.btn-close[data-form]', function(e) {
        e.preventDefault();
        $(`#${$(this).data('form')}`).hide();
    });
}

function cerrarSesion() {
    sessionStorage.removeItem("sesion_activa");
    location.reload();
}

// Deja el formulario en modo "nuevo" o "modificar"
function prepararFormUsuario(u) {
    const frm = $('#frmUsuarios');
    if (frm.length === 0) return;
    frm[0].reset();
    if (u) {
        $('#accion_usuario').val('modificar');
        $('#idUsuario').val(u.idUsuario);
        $('#usuario').val(u.usuario);
        $('#nombre').val(u.nombre);
        $('#direccion').val(u.direccion);
        $('#telefono').val(u.telefono);
        $('#clave').prop('required', false).attr('placeholder', 'Vacía = conservar la actual');
        $('#tituloUsuarios').text('Modificar usuario');
    } else {
        $('#accion_usuario').val('nuevo');
        $('#idUsuario').val('');
        $('#clave').prop('required', true).attr('placeholder', 'Clave');
        $('#tituloUsuarios').text('Registrar usuario');
    }
}

function refrescarListado() {
    if ($('#busqueda_usuarios > form').length > 0) {
        listarUsuarios($('#inputBusquedaUsuario').val() || '');
    }
}

function listarUsuarios(termino = '') {
    $.getJSON('/usuarios', { buscar: termino })
        .done(data => {
            listaUsuarios = Array.isArray(data) ? data : [];
            let html = '';
            if (listaUsuarios.length > 0) {
                listaUsuarios.forEach(u => {
                    html += `<tr>
                        <td>${esc(u.idUsuario)}</td>
                        <td>${esc(u.usuario)}</td>
                        <td>${esc(u.nombre)}</td>
                        <td>${esc(u.direccion)}</td>
                        <td>${esc(u.telefono)}</td>
                        <td class="text-nowrap">
                            <button type="button" class="btn btn-warning btn-sm btn-editar" data-id="${Number(u.idUsuario)}">Editar</button>
                            <button type="button" class="btn btn-danger btn-sm btn-eliminar" data-id="${Number(u.idUsuario)}">Eliminar</button>
                        </td>
                    </tr>`;
                });
            } else {
                html = `<tr><td colspan="6" class="text-center">No se encontraron registros</td></tr>`;
            }
            $('#tabla_usuarios_body').html(html);
        })
        .fail(() => alertify.error('No se pudo consultar los usuarios'));
}

function inicializarEventosFormulario(form) {
    // Evento Login
    if (form === 'login') {
        $('#frmLogin').on('submit', function(e) {
            e.preventDefault();
            const datos = {
                modulo: 'login',
                usuario: $('#usuario_login').val().trim(),
                clave: $('#clave_login').val()
            };

            enviar(datos, function(response) {
                if (response.status === 'ok') {
                    sessionStorage.setItem("sesion_activa", JSON.stringify(response.usuario));
                    alertify.success("¡Bienvenido al sistema!");
                    $('#login').empty();
                    $("#mainNavbar").removeClass('d-none');
                } else {
                    alertify.error(response.msg);
                }
            });
        });
        $('#usuario_login').trigger('focus');
    }

    // Evento Registrar / Modificar Usuario
    if (form === 'usuarios') {
        prepararFormUsuario();
        $('#frmUsuarios').on('submit', function(e) {
            e.preventDefault();
            const datos = {
                modulo: 'usuarios',
                accion: $('#accion_usuario').val(),
                idUsuario: $('#idUsuario').val(),
                usuario: $('#usuario').val().trim(),
                clave: $('#clave').val(),
                nombre: $('#nombre').val().trim(),
                direccion: $('#direccion').val().trim(),
                telefono: $('#telefono').val().trim()
            };

            enviar(datos, function(response) {
                if (response.msg === 'ok') {
                    alertify.success("Operación realizada con éxito");
                    prepararFormUsuario();
                    $('#usuarios').hide();
                    refrescarListado();
                } else {
                    alertify.error("Error: " + response.msg);
                }
            });
        });
    }

    // Evento Búsqueda y Tabla Interactiva
    if (form === 'busqueda_usuarios') {
        $('#frmBusquedaUsuarios').on('submit', e => e.preventDefault());
        $('#inputBusquedaUsuario').on('keyup', function() {
            listarUsuarios($(this).val());
        });
        listarUsuarios();
    }
}

function editarUsuario(u) {
    cargarForm('usuarios', () => {
        $('#usuarios').show();
        prepararFormUsuario(u);
    });
}

function eliminarUsuario(id) {
    let sesion = null;
    try { sesion = JSON.parse(sessionStorage.getItem("sesion_activa")); } catch (e) { sesion = null; }
    if (sesion && Number(sesion.idUsuario) === Number(id)) {
        alertify.warning("No puede eliminar el usuario con el que inició sesión");
        return;
    }

    alertify.confirm("Confirmación", "¿Desea eliminar este usuario?", function() {
        enviar({ modulo: 'usuarios', accion: 'eliminar', idUsuario: id }, function(response) {
            if (response.msg === 'ok') {
                alertify.success("Usuario eliminado correctamente");
                refrescarListado();
            } else {
                alertify.error("No se pudo eliminar: " + response.msg);
            }
        });
    }, function() {});
}
