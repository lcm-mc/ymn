
(async () => {
  const b = await yunmo.createWidget('QPushButton', { text: 'go' });
  await yunmo.addToLayout(b);
  console.error('[PLUGIN] button handle = ' + b);
  yunmo.on('click_' + b, async () => {
    console.error('[PLUGIN] CLICK EVENT RECEIVED');
    await yunmo.setText(b, 'clicked-ok');
    console.error('[PLUGIN] setText done');
  });
})();
