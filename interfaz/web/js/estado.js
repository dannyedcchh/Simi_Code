// Estado compartido del cliente.
export const estado = {
  lote: null,          // id del lote en el servidor
  datos: null,         // respuesta del último análisis
  params: { k: 5, num_perm: 128, umbral: 0.8, auto: true, b: 9, r: 13, exhaustivo: false,
            norm_id: true, norm_lit: true, semilla: 1,
            min_tokens: 0, codigo_base: "" },
  ver: "sospechosos",  // pares visibles en el ranking
  filtro: "",
  vista: "constelacion",
  seleccion: null,     // {a, b}
  matriz: null,
};
