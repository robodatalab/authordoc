import type { Cell } from "./cell";

export const ANY_KIND = "*";

interface RegisteredCellType {
    deserialize(text: string): Cell;
}

const REGISTERED_CELL_TYPES = new Map<string, RegisteredCellType>();

export function register(kind: string): (cellType: RegisteredCellType, context: ClassDecoratorContext) => void {
    function registerCellType(cellType: RegisteredCellType, _context: ClassDecoratorContext): void {
        REGISTERED_CELL_TYPES.set(kind, cellType);
    }
    return registerCellType;
}

export function registeredCellType(kind: string): RegisteredCellType | undefined {
    const anyKindCellType = REGISTERED_CELL_TYPES.get(ANY_KIND);
    const cellType = REGISTERED_CELL_TYPES.get(kind) ?? anyKindCellType;
    return cellType;
}
