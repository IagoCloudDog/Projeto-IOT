// Google Apps Script - Para receber dados via webhook e gravar no Google Sheets
// Cole este codigo no Editor de Scripts do Google Sheets
// Acesse: Extensoes > Apps Script

// INSTRUCOES:
// 1. Crie uma planilha no Google Sheets
// 2. Va em Extensoes > Apps Script
// 3. Cole este codigo
// 4. Clique em "Implantar" > "Nova implantacao"
// 5. Tipo: "App da Web"
// 6. Executar como: "Eu"
// 7. Quem tem acesso: "Qualquer pessoa"
// 8. Copie a URL gerada e cole no Node-RED (no node "Preparar Google Sheets")

function doPost(e) {
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    var data = JSON.parse(e.postData.contents);
    
    // Se a planilha estiver vazia, adiciona cabecalhos
    if (sheet.getLastRow() === 0) {
      sheet.appendRow([
        "Timestamp",
        "Tipo",
        "Temperatura (C)",
        "Umidade (%)",
        "Luminosidade (%)",
        "Gas (%)",
        "Presenca",
        "Alerta"
      ]);
    }
    
    // Adiciona linha com os dados
    sheet.appendRow([
      data.timestamp || new Date().toISOString(),
      data.tipo || "registro",
      data.temperatura || "",
      data.umidade || "",
      data.luminosidade || "",
      data.gas || "",
      data.presenca || "",
      data.alerta || ""
    ]);
    
    // Se for um alerta, envia email
    if (data.alerta && data.alerta !== "") {
      enviarEmailAlerta(data);
    }
    
    return ContentService.createTextOutput(
      JSON.stringify({"status": "success"})
    ).setMimeType(ContentService.MimeType.JSON);
    
  } catch (error) {
    return ContentService.createTextOutput(
      JSON.stringify({"status": "error", "message": error.toString()})
    ).setMimeType(ContentService.MimeType.JSON);
  }
}

function enviarEmailAlerta(data) {
  var email = "SEU_EMAIL@gmail.com"; // Substitua pelo seu email
  var assunto = "[CASA SMART] Alerta de Seguranca!";
  var corpo = "ALERTA DO SISTEMA DE AUTOMACAO RESIDENCIAL\n\n" +
              "Data/Hora: " + data.timestamp + "\n" +
              "Tipo: " + data.tipo + "\n" +
              "Mensagem: " + data.alerta + "\n\n" +
              "---\n" +
              "Sistema Casa Smart IoT - ESP32";
  
  MailApp.sendEmail(email, assunto, corpo);
}

// Funcao para teste
function doGet(e) {
  return ContentService.createTextOutput(
    "Google Sheets Webhook ativo! Use POST para enviar dados."
  );
}
