export class StoryWordRange {
    constructor(
        readonly cellId: string,
        readonly start: number,
        readonly end: number,
    ) {}

    overlaps(other: StoryWordRange): boolean {
        return (
            this.cellId === other.cellId &&
            this.start < other.end &&
            other.start < this.end
        );
    }
}
