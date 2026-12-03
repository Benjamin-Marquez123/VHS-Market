// Vista previa de la imagen antes de publicar (RF-17)
document.addEventListener("DOMContentLoaded", function () {
  var input = document.getElementById("id_imagen");
  var vista = document.getElementById("vista-previa");
  if (!input || !vista) return;
  input.addEventListener("change", function () {
    var archivo = input.files && input.files[0];
    if (!archivo) { vista.style.display = "none"; return; }
    if (archivo.size > 3 * 1024 * 1024) {
      alert("La imagen no puede superar 3 MB.");
      input.value = ""; vista.style.display = "none"; return;
    }
    vista.src = URL.createObjectURL(archivo);
    vista.style.display = "block";
  });
});
