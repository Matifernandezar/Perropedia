// Registro de escenas animadas: `componente` de video.json → componente de React.
// Cada video suma las suyas: importar desde "./<tema>/escenas" y agregarlas acá como "<tema>/<escena>".
import React from "react";
import { AbsoluteFill } from "remotion";
import type { EscenaAnimada } from "../video/tipos";
import canal from "../../config/canal.json";
import { PlacaFinal } from "./kit/redes";
import * as cola from "./cola/escenas";
import * as calor from "./calor/escenas";

// Placa de marca sola: para probarla o como cierre rápido de un borrador.
const PlacaMarca: React.FC<{ escena: EscenaAnimada }> = () => <PlacaFinal titulo="¿*A* o *B*?" bajada="Comentá abajo" aviso={canal.aviso} fondo={1} />;

const REGISTRO: Record<string, React.FC<{ escena: EscenaAnimada }>> = {
  "marca/placa": PlacaMarca,
  "cola/gancho": cola.Gancho,
  "cola/tension": cola.Tension,
  "cola/amistosa": cola.Amistosa,
  "cola/lado": cola.Lado,
  "cola/experimento": cola.Experimento,
  "cola/cerebro": cola.Cerebro,
  "cola/notan": cola.Notan,
  "cola/error": cola.ErrorCola,
  "cola/leer": cola.Leer,
  "cola/cierre": cola.Cierre,
  "calor/gancho": calor.Gancho,
  "calor/contexto": calor.Contexto,
  "calor/senales": calor.Senales,
  "calor/regla": calor.Regla,
  "calor/pasos": calor.Pasos,
  "calor/agua": calor.Agua,
  "calor/aire": calor.Aire,
  "calor/clinica": calor.Clinica,
  "calor/aviso": calor.Aviso,
  "calor/cierre": calor.Cierre,
};

export const EscenaEspecial: React.FC<{ escena: EscenaAnimada }> = ({ escena }) => {
  const C = REGISTRO[escena.componente];
  if (!C) {
    return (
      <AbsoluteFill style={{ background: "#17222E", color: "#FFF6E8", fontSize: 48, padding: 80, justifyContent: "center", fontFamily: "sans-serif" }}>
        Falta la escena «{escena.componente}» en src/especiales/index.tsx
      </AbsoluteFill>
    );
  }
  return <C escena={escena} />;
};

export const PlacaDemo: React.FC = () => <PlacaMarca escena={{ id: "placa", tipo: "animada", componente: "marca/placa", narracion: "" }} />;
