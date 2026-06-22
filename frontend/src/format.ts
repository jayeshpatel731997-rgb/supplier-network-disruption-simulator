const supplierCodes: Record<string, string> = {
  buyer: 'BUYER',
  tier1_assembly: 'T1-1',
  tier1_controls: 'T1-2',
  tier2_precision: 'T2-1',
  tier2_electro: 'T2-2',
  tier2_polymer: 'T2-3',
  tier3_alloy: 'T3-1',
  tier3_resin: 'T3-2',
}

export function supplierCode(supplierId: string) {
  return supplierCodes[supplierId] ?? supplierId.replaceAll('_', '-').toUpperCase()
}

