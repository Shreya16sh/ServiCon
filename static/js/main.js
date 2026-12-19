// ServiCon global JS – auto-dismiss alerts
document.querySelectorAll('.sc-alert').forEach(a=>setTimeout(()=>bootstrap.Alert.getOrCreateInstance(a).close(),5000));
