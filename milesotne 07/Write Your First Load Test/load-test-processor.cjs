function setQuoteId(requestParams, context, events, done) {
  context.vars.quoteId = Math.floor(Math.random() * 1000) + 1;
  return done();
}

module.exports = { setQuoteId };
