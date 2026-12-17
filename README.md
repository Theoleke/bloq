[README.md](https://github.com/user-attachments/files/36474267/README.md)
# BLOQ

Multi-chain asset optimisation interface: discover yield strategies, read how each vault works, connect a wallet, and track balances across seven networks (Ethereum, Base, Arbitrum, Optimism, Polygon, Avalanche, Solana).

Static site, no build step. Open `index.html` or serve the folder.

```
python3 -m http.server 8000      # then open http://localhost:8000
```

## What is in it
- Public site: hero, earning categories, ecosystem, token, news, docs, support, legal.
- App: overview, earn (filters, search, sorting), vault detail, positions, rewards, analytics (candles, area, volume, 7/30/90D), token hub, settings.
- Wallets: EIP-6963 discovery for EVM wallets (MetaMask, Trust Wallet, Coinbase Wallet, Rabby and others), Phantom and Solflare for Solana, mobile deep links, network detection and switching, account and chain change handling.
- Real wallet reads: native and USDC balances through the connected provider (Solana balance through JSON-RPC). Balance and insufficient-funds checks run against these.
- Accessibility: keyboard-operable tabs, labelled controls, chart alternatives, reduced-motion support.
- Responsive from 360px to wide desktop.

## Architecture
Single `index.html`: config objects (`CHAIN`, `V` vaults, `USDC`), a hash router, view functions that return markup, and one delegated event layer. State lives in one object (`st`), preferences persist to `localStorage`.

## Plugging in real vaults
Vaults are defined in the `V` array. `config.js` overrides any vault by `id` without touching the app code:

```js
window.BLOQ_VAULTS = [
  { id: 5, contract: '0xVAULT', asset: '0xTOKEN', dec: 6, apy: 6.8, tvl: 97400 }
];
```

A vault with `contract` (an ERC-4626 vault) and `asset` (its ERC-20 token) gets live deposits (allowance check, approve, deposit), withdrawals (redeem), and position reads (`balanceOf`, `convertToAssets`) through the connected wallet, with pending, confirmed, rejected and failed states and explorer links. Vaults without a contract show no deposit action. APY and TVL values come from the same config; production would read them from the contracts or an indexer.

## Tests
Playwright (Python) scripts in `tests/` click every control on every page and run wallet flows against a mocked provider.

```
pip install playwright && playwright install chromium
python3 -m http.server 8000 &
python3 tests/click_audit.py laptop 1280 top,app,app-earn
python3 tests/wallet_flow.py
```

## Deploy
Any static host. Cloudflare Pages (Direct Upload), Netlify and GitHub Pages all work. `_headers` sets a strict Content-Security-Policy and security headers. After deploying, replace `https://YOUR-DOMAIN/og.png` in `index.html` with your address so link previews show the share image.
