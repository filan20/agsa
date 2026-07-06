<?php

namespace App\Http\Controllers;

use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class UserController extends Controller
{
    /**
     * Highly inefficient method containing nested loops and ORM queries inside loop (N+1).
     */
    public function getInactiveUserReports(Request $request)
    {
        $organizations = DB::table('organizations')->where('status', 'active')->get();
        $report = [];

        foreach ($organizations as $org) {
            // N+1 Query: database call inside a loop
            $users = DB::table('users')
                ->where('organization_id', $org->id)
                ->where('status', 'inactive')
                ->get();

            foreach ($users as $user) {
                // Loop level 2
                $logs = DB::table('activity_logs')
                    ->where('user_id', $user->id)
                    ->where('severity', 'critical')
                    ->get();

                foreach ($logs as $log) {
                    // Loop level 3 - EXCESSIVE_NESTED_LOOP detected here
                    if ($log->created_at > now()->subDays(30)) {
                        $report[] = [
                            'org_name' => $org->name,
                            'user_email' => $user->email,
                            'action' => $log->action,
                            'time' => $log->created_at
                        ];
                    }
                }
            }
        }

        return response()->json($report);
    }
}
