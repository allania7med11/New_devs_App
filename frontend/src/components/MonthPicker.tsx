import React, { useState } from 'react';
import { Button } from './ui/button';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from './ui/dropdown-menu';

export interface Period {
    year: number;
    month: number; // 1-12
}

interface MonthPickerProps {
    value: Period | null; // null = all time
    onChange: (value: Period | null) => void;
}

const MIN_YEAR = 2020;
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

// Selection only (no typing): pick a year with the arrows, then a month.
export const MonthPicker: React.FC<MonthPickerProps> = ({ value, onChange }) => {
    const maxYear = new Date().getFullYear();
    const [viewYear, setViewYear] = useState(value?.year ?? maxYear);

    const label = value
        ? new Date(value.year, value.month - 1).toLocaleString(undefined, { month: 'long', year: 'numeric' })
        : 'All time';

    return (
        <DropdownMenu onOpenChange={(open) => open && setViewYear(value?.year ?? maxYear)}>
            <DropdownMenuTrigger asChild>
                <Button variant="outline" className="min-w-[160px] justify-between border-gray-300 font-normal text-gray-700">
                    {label}
                    <span className="ml-2 text-gray-400">▾</span>
                </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-64 p-2">
                <div className="flex items-center justify-between mb-2">
                    <Button variant="ghost" size="sm" aria-label="Previous year" disabled={viewYear <= MIN_YEAR} onClick={() => setViewYear(viewYear - 1)}>‹</Button>
                    <span className="text-sm font-medium text-gray-900">{viewYear}</span>
                    <Button variant="ghost" size="sm" aria-label="Next year" disabled={viewYear >= maxYear} onClick={() => setViewYear(viewYear + 1)}>›</Button>
                </div>
                <div className="grid grid-cols-3 gap-1">
                    {MONTHS.map((name, i) => {
                        const selected = value?.year === viewYear && value.month === i + 1;
                        return (
                            <DropdownMenuItem
                                key={name}
                                onSelect={() => onChange({ year: viewYear, month: i + 1 })}
                                className={`justify-center text-sm ${selected ? 'bg-primary text-white focus:bg-primary focus:text-white' : ''}`}
                            >
                                {name}
                            </DropdownMenuItem>
                        );
                    })}
                </div>
                <DropdownMenuSeparator />
                <DropdownMenuItem onSelect={() => onChange(null)} className="justify-center text-sm">
                    All time
                </DropdownMenuItem>
            </DropdownMenuContent>
        </DropdownMenu>
    );
};
